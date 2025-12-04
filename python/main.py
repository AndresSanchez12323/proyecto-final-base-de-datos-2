import json
import time
import psycopg2
from neo4j import GraphDatabase

# --- CONFIGURACIÓN ---
PG_CONFIG = {
    'dbname': 'red_social_db',
    'user': 'admin',
    'password': 'password123',
    'host': 'db_sql'
}

NEO4J_URI = "bolt://db_neo4j:7687"
NEO4J_AUTH = ("neo4j", "password123")

class MigradorPoliglota:
    def __init__(self):
        self.pg_conn = None
        self.neo_driver = None
        self.connect()

    def connect(self):
        # Retry for Postgres
        print("Conectando a PostgreSQL...")
        for i in range(30):
            try:
                self.pg_conn = psycopg2.connect(**PG_CONFIG)
                print("Conexión a PostgreSQL exitosa.")
                break
            except Exception as e:
                print(f"Esperando a PostgreSQL... ({i+1}/30)")
                time.sleep(2)
        else:
             print("Error: No se pudo conectar a PostgreSQL.")
             exit(1)

        # Retry for Neo4j
        print("Conectando a Neo4j...")
        self.neo_driver = GraphDatabase.driver(NEO4J_URI, auth=NEO4J_AUTH)
        for i in range(60): # Neo4j can be slow
            try:
                self.neo_driver.verify_connectivity()
                print("Conexión a Neo4j exitosa.")
                break
            except Exception as e:
                print(f"Esperando a Neo4j... ({i+1}/60)")
                time.sleep(2)
        else:
             print("Error: No se pudo conectar a Neo4j.")
             exit(1)

    def cargar_datos_json(self):
        print("Cargando datos desde data.json a PostgreSQL...")
        try:
            with open('data.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            cur = self.pg_conn.cursor()
            
            # Insertar Usuarios
            for u in data['usuarios']:
                cur.execute(
                    "INSERT INTO usuarios (nombre, email, pais) VALUES (%s, %s, %s) ON CONFLICT (email) DO NOTHING",
                    (u['nombre'], u['email'], u['pais'])
                )
            
            self.pg_conn.commit()

            # Insertar Publicaciones
            for p in data['publicaciones']:
                # Obtener ID autor
                cur.execute("SELECT id_usuario FROM usuarios WHERE email = %s", (p['autor_email'],))
                res = cur.fetchone()
                if res:
                    autor_id = res[0]
                    cur.execute(
                        "INSERT INTO publicaciones (texto_contenido, autor_id) VALUES (%s, %s)",
                        (p['texto'], autor_id)
                    )

            # Insertar Amistades usando el SP
            for a in data['amistades']:
                cur.execute("SELECT id_usuario FROM usuarios WHERE email = %s", (a['solicitante'],))
                id1 = cur.fetchone()
                cur.execute("SELECT id_usuario FROM usuarios WHERE email = %s", (a['receptor'],))
                id2 = cur.fetchone()
                
                if id1 and id2:
                    # Usamos el SP creado en Fase 2
                    try:
                        cur.execute("CALL crear_amistad(%s, %s)", (id1[0], id2[0]))
                    except Exception as e:
                        print(f"Aviso al crear amistad: {e}")
                        self.pg_conn.rollback()
                    else:
                        self.pg_conn.commit()

            cur.close()
            print("Datos JSON cargados en PostgreSQL correctamente.")
        except Exception as e:
            print(f"Error cargando JSON: {e}")
            self.pg_conn.rollback()

    def obtener_usuarios_pg(self):
        cursor = self.pg_conn.cursor()
        cursor.execute("SELECT id_usuario, nombre, email FROM usuarios")
        return cursor.fetchall()

    def obtener_amistades_pg(self):
        # Los alumnos deben crear el query para traer solo amistades ACEPTADAS
        cursor = self.pg_conn.cursor()
        cursor.execute("SELECT usuario_solicitante_id, usuario_receptor_id FROM amistades WHERE estado = 'ACEPTADA'")
        return cursor.fetchall()

    def crear_nodo_usuario_neo4j(self, tx, user_id, nombre, email):
        # Cypher para crear nodo
        query = """
        MERGE (p:Persona {id_sql: $id})
        SET p.nombre = $nombre, p.email = $email
        """
        tx.run(query, id=user_id, nombre=nombre, email=email)

    def crear_relacion_amistad_neo4j(self, tx, id1, id2):
        # Cypher para crear relación
        query = """
        MATCH (p1:Persona {id_sql: $id1})
        MATCH (p2:Persona {id_sql: $id2})
        MERGE (p1)-[:AMIGO_DE]->(p2)
        """
        tx.run(query, id1=id1, id2=id2)

    def ejecutar_migracion(self):
        print("\n--- INICIANDO MIGRACIÓN (Fase 3) ---")
        # 1. Migrar Usuarios
        usuarios = self.obtener_usuarios_pg()
        with self.neo_driver.session() as session:
            for u in usuarios:
                # print(f"Migrando usuario: {u[1]}")
                session.execute_write(self.crear_nodo_usuario_neo4j, u[0], u[1], u[2])
        print(f"Migrados {len(usuarios)} usuarios.")

        # 2. Migrar Amistades
        amistades = self.obtener_amistades_pg()
        with self.neo_driver.session() as session:
            for am in amistades:
                # print(f"Creando amistad entre ID {am[0]} y {am[1]}")
                session.execute_write(self.crear_relacion_amistad_neo4j, am[0], am[1])
        print(f"Migradas {len(amistades)} amistades.")
        print("Migración completada con éxito.")

    def consultas_grafo(self):
        print("\n--- CONSULTAS DE GRAFO (Fase 4) ---")
        query = """
        MATCH (p:Persona)-[:AMIGO_DE]->(amigo)-[:AMIGO_DE]->(fof)
        WHERE NOT (p)-[:AMIGO_DE]->(fof) AND p <> fof
        RETURN p.nombre AS Usuario, fof.nombre AS Recomendacion_Amigo
        LIMIT 10
        """
        print("Ejecutando consulta: 'Recomendar amigos de amigos'...")
        with self.neo_driver.session() as session:
            result = session.run(query)
            print(f"{'Usuario':<20} | {'Recomendación':<20}")
            print("-" * 45)
            for record in result:
                print(f"{record['Usuario']:<20} | {record['Recomendacion_Amigo']:<20}")
        
        print("\n--- EXPLICACIÓN: GRAFOS VS SQL ---")
        print("Ventaja de usar grafos para 'amigos de amigos':")
        print("En SQL, esta consulta requiere hacer un self-join de la tabla 'amistades' dos veces (A->B->C).")
        print("Si la tabla tiene millones de filas, el JOIN es muy costoso (O(N*logN) o peor).")
        print("En Neo4j, encontrar amigos de amigos es simplemente recorrer punteros en memoria.")
        print("La complejidad depende solo del número de amigos, no del tamaño total de la base de datos (O(k)).")
        print("Esto se llama 'Index-Free Adjacency'.")

    def cerrar(self):
        if self.pg_conn:
            self.pg_conn.close()
        if self.neo_driver:
            self.neo_driver.close()

if __name__ == "__main__":
    app = MigradorPoliglota()
    app.cargar_datos_json() # Automatización JSON
    app.ejecutar_migracion()
    app.consultas_grafo()
    app.cerrar()
