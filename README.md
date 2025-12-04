# Proyecto Final Base de Datos 2 - Red Social "AmigosDB"

## 📋 Descripción del Proyecto

Este proyecto implementa una **arquitectura de persistencia políglota** para una red social, combinando dos bases de datos diferentes:

- **PostgreSQL**: Para almacenar datos estructurados (usuarios, publicaciones, comentarios, amistades)
- **Neo4j**: Para modelar y consultar relaciones sociales como un grafo
- **Python**: Para automatizar la carga de datos y migración entre bases de datos
- **Docker**: Para orquestar todos los servicios en contenedores

---

## 🎯 Objetivos del Proyecto

1. **Diseño SQL**: Crear tablas "sucias" y corregirlas con integridad referencial
2. **Lógica de Negocio**: Implementar procedimientos almacenados y vistas
3. **ETL**: Automatizar carga masiva de datos desde JSON
4. **Migración**: Transferir datos relacionales a un modelo de grafo
5. **Consultas de Grafo**: Demostrar ventajas de Neo4j para relaciones complejas

---

## 🏗️ Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────────┐
│                     DOCKER COMPOSE                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  PostgreSQL  │  │    Neo4j     │  │   pgAdmin    │     │
│  │   (db_sql)   │  │ (db_neo4j)   │  │  (pgadmin)   │     │
│  │              │  │              │  │              │     │
│  │  Puerto:5432 │  │  Puerto:7687 │  │  Puerto:5050 │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│         ▲                ▲                                  │
│         │                │                                  │
│         └────────┬───────┘                                  │
│                  │                                          │
│         ┌────────▼─────────┐                                │
│         │  Python ETL App  │                                │
│         │  (app_python)    │                                │
│         │                  │                                │
│         │  - Carga JSON    │                                │
│         │  - Migra datos   │                                │
│         │  - Consultas     │                                │
│         └──────────────────┘                                │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 📦 Requisitos Previos

### 1. **Instalar Docker Desktop**

#### Windows:
1. Descarga Docker Desktop desde: https://www.docker.com/products/docker-desktop/
2. Ejecuta el instalador `Docker Desktop Installer.exe`
3. Sigue las instrucciones del asistente de instalación
4. **Reinicia tu computadora** (importante)
5. Abre Docker Desktop y espera a que aparezca "Docker is running"

#### Linux:
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install docker.io docker-compose-plugin

# Fedora
sudo dnf install docker docker-compose-plugin

# Iniciar servicio
sudo systemctl start docker
sudo systemctl enable docker
```

#### macOS:
1. Descarga Docker Desktop para Mac desde el sitio oficial
2. Arrastra Docker.app a la carpeta Aplicaciones
3. Abre Docker Desktop desde Aplicaciones

### 2. **Verificar Instalación**

Abre una terminal y ejecuta:

```powershell
# Windows PowerShell
docker --version
docker compose version

# Deberías ver algo como:
# Docker version 24.0.x
# Docker Compose version v2.x.x
```

### 3. **Puertos Requeridos**

Asegúrate de que estos puertos estén disponibles:
- `5432`: PostgreSQL
- `5050`: pgAdmin
- `7474`: Neo4j Browser (interfaz web)
- `7687`: Neo4j Bolt (protocolo de conexión)

---

## 🚀 Instalación y Puesta en Marcha

### **Paso 1: Clonar o Descargar el Proyecto**

```bash
cd C:\Users\tu_usuario\Videos
# Si ya tienes el proyecto, navega a él:
cd proyecto-final-base-de-datos-2
```

### **Paso 2: Verificar Estructura del Proyecto**

Asegúrate de tener esta estructura:

```
proyecto-final-base-de-datos-2/
│
├── docker-compose.yml          # Orquestación de servicios
├── README.md                   # Este archivo
│
├── sql/
│   └── init.sql               # Script de inicialización PostgreSQL
│
└── python/
    ├── Dockerfile             # Imagen Docker para Python
    ├── requirements.txt       # Dependencias Python
    ├── main.py               # Script ETL principal
    └── data.json             # Datos de ejemplo (31 usuarios)
```

### **Paso 3: Construir y Levantar los Contenedores**

```powershell
# Desde el directorio raíz del proyecto
docker compose up --build

# O si prefieres ejecutar en segundo plano:
docker compose up -d --build
```

**¿Qué hace este comando?**
1. Construye la imagen Docker para la aplicación Python
2. Descarga las imágenes de PostgreSQL, Neo4j y pgAdmin
3. Crea y levanta 4 contenedores:
   - `proyecto_sql` (PostgreSQL)
   - `proyecto_neo4j` (Neo4j)
   - `proyecto_python` (Aplicación ETL)
   - `proyecto_pgadmin` (Administrador PostgreSQL)
4. Ejecuta automáticamente [`sql/init.sql`](sql/init.sql)
5. Ejecuta automáticamente [`python/main.py`](python/main.py)

### **Paso 4: Observar el Proceso**

Si ejecutaste sin `-d`, verás los logs en tiempo real:

```
proyecto_sql     | PostgreSQL init process complete; ready for start up.
proyecto_neo4j   | Started.
proyecto_python  | Conectando a PostgreSQL...
proyecto_python  | Conexión a PostgreSQL exitosa.
proyecto_python  | Conectando a Neo4j...
proyecto_python  | Conexión a Neo4j exitosa.
proyecto_python  | Cargando datos desde data.json a PostgreSQL...
proyecto_python  | Datos JSON cargados correctamente.
proyecto_python  | --- INICIANDO MIGRACIÓN (Fase 3) ---
proyecto_python  | Migrados 31 usuarios.
proyecto_python  | Migradas 22 amistades.
proyecto_python  | Migradas 9 publicaciones.
proyecto_python  | --- CONSULTAS DE GRAFO (Fase 4) ---
proyecto_python  | Usuario              | Recomendación
proyecto_python  | Ana Garcia          | David Ruiz
...
```

### **Paso 5: Acceder a las Interfaces Web**

Una vez que los contenedores estén corriendo, abre tu navegador:

#### **Neo4j Browser**
- URL: http://localhost:7475
- Usuario: `neo4j`
- Contraseña: `password123`
- **Primera vez**: Te pedirá cambiar la contraseña, puedes mantener `password123`

#### **pgAdmin (Administrador PostgreSQL)**
- URL: http://localhost:5050
- Email: `admin@admin.com`
- Contraseña: `root`

**Conectar a PostgreSQL desde pgAdmin:**
1. Clic derecho en "Servers" → "Register" → "Server"
2. Pestaña "General":
   - Name: `AmigosDB`
3. Pestaña "Connection":
   - Host: `db_sql` (nombre del contenedor)
   - Port: `5432`
   - Maintenance database: `red_social_db`
   - Username: `admin`
   - Password: `password123`
4. Clic en "Save"

---

## 🔧 Cómo Funciona el Sistema

### **1. Inicialización de PostgreSQL** ([`sql/init.sql`](sql/init.sql))

Cuando el contenedor de PostgreSQL inicia por primera vez, ejecuta automáticamente este script:

#### **Fase 1: Creación de Tablas "Sucias"**
```sql
CREATE TABLE usuarios (
    id_usuario SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    pais VARCHAR(50)
);

CREATE TABLE publicaciones (
    id_publicacion SERIAL PRIMARY KEY,
    texto_contenido TEXT NOT NULL,
    autor_id INT,  -- Sin FK inicialmente (tabla "sucia")
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE comentarios (...);
CREATE TABLE amistades (...);
```

**Propósito**: Simular una base de datos mal diseñada que necesita corrección.

#### **Fase 2: Corrección con ALTER TABLE**
```sql
-- Agregar integridad referencial
ALTER TABLE publicaciones 
    ADD CONSTRAINT fk_publicaciones_autor 
    FOREIGN KEY (autor_id) REFERENCES usuarios(id_usuario) 
    ON DELETE CASCADE;

ALTER TABLE comentarios 
    ADD CONSTRAINT fk_comentarios_usuario 
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id_usuario) 
    ON DELETE CASCADE;

ALTER TABLE comentarios 
    ADD CONSTRAINT fk_comentarios_publicacion 
    FOREIGN KEY (publicacion_id) REFERENCES publicaciones(id_publicacion) 
    ON DELETE CASCADE;

ALTER TABLE amistades 
    ADD CONSTRAINT fk_amistades_solicitante 
    FOREIGN KEY (usuario_solicitante_id) REFERENCES usuarios(id_usuario) 
    ON DELETE CASCADE;

ALTER TABLE amistades 
    ADD CONSTRAINT fk_amistades_receptor 
    FOREIGN KEY (usuario_receptor_id) REFERENCES usuarios(id_usuario) 
    ON DELETE CASCADE;

-- Evitar que alguien sea amigo de sí mismo
ALTER TABLE amistades 
    ADD CONSTRAINT check_no_auto_amistad 
    CHECK (usuario_solicitante_id <> usuario_receptor_id);
```

#### **Fase 3: Procedimientos Almacenados**
```sql
CREATE OR REPLACE PROCEDURE crear_amistad(p_id1 INT, p_id2 INT)
LANGUAGE plpgsql AS $$
BEGIN
    -- Verifica que no exista la amistad
    IF NOT EXISTS (
        SELECT 1 FROM amistades 
        WHERE (usuario_solicitante_id = p_id1 AND usuario_receptor_id = p_id2)
           OR (usuario_solicitante_id = p_id2 AND usuario_receptor_id = p_id1)
    ) THEN
        INSERT INTO amistades (usuario_solicitante_id, usuario_receptor_id, estado)
        VALUES (p_id1, p_id2, 'ACEPTADA');
    END IF;
END;
$$;
```

**Uso**: Simplifica la creación de amistades con validación automática.

#### **Fase 4: Vistas**
```sql
CREATE OR REPLACE VIEW feed_noticias AS
SELECT 
    u.nombre AS autor,
    p.texto_contenido AS publicacion,
    p.fecha_creacion,
    COUNT(c.id_comentario) AS cantidad_comentarios
FROM publicaciones p
JOIN usuarios u ON p.autor_id = u.id_usuario
LEFT JOIN comentarios c ON p.id_publicacion = c.publicacion_id
GROUP BY u.nombre, p.texto_contenido, p.fecha_creacion
ORDER BY p.fecha_creacion DESC;
```

**Uso**: Consultas rápidas del feed de noticias con conteo de comentarios.

---

### **2. Script Python ETL** ([`python/main.py`](python/main.py))

La aplicación Python se ejecuta automáticamente y realiza 4 tareas:

#### **Tarea 1: Conectar a las Bases de Datos**
```python
def connect(self):
    # Reintentos para PostgreSQL (30 intentos, 2 segundos cada uno)
    for i in range(30):
        try:
            self.pg_conn = psycopg2.connect(**PG_CONFIG)
            break
        except:
            time.sleep(2)
    
    # Reintentos para Neo4j (60 intentos, Neo4j tarda más)
    for i in range(60):
        try:
            self.neo_driver.verify_connectivity()
            break
        except:
            time.sleep(2)
```

**¿Por qué los reintentos?**  
Los contenedores se inician en paralelo, pero PostgreSQL y Neo4j necesitan tiempo para estar completamente listos. Los reintentos aseguran que la aplicación espere hasta que las bases de datos estén disponibles.

#### **Tarea 2: Cargar Datos desde JSON** ([`python/data.json`](python/data.json))
```python
def cargar_datos_json(self):
    with open('data.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 1. Insertar 31 usuarios
    for u in data['usuarios']:
        cursor.execute(
            "INSERT INTO usuarios (nombre, email, pais) VALUES (%s, %s, %s) 
             ON CONFLICT (email) DO NOTHING",
            (u['nombre'], u['email'], u['pais'])
        )
    
    # 2. Insertar 9 publicaciones
    for p in data['publicaciones']:
        cursor.execute("SELECT id_usuario FROM usuarios WHERE email = %s", 
                      (p['autor_email'],))
        autor_id = cursor.fetchone()[0]
        cursor.execute(
            "INSERT INTO publicaciones (texto_contenido, autor_id) VALUES (%s, %s)",
            (p['texto'], autor_id)
        )
    
    # 3. Insertar 22 amistades usando el procedimiento almacenado
    for a in data['amistades']:
        cursor.execute("CALL crear_amistad(%s, %s)", (id1, id2))
```

**Datos de ejemplo** (ver [`data.json`](python/data.json)):
- **31 usuarios**: Ana Garcia, Carlos Perez, Lionel Messi, Bob Esponja, etc.
- **9 publicaciones**: Contenido de ejemplo
- **22 amistades**: Red de relaciones sociales

#### **Tarea 3: Migración a Neo4j**
```python
def ejecutar_migracion(self):
    # 1. Migrar usuarios como nodos :Persona
    usuarios = self.obtener_usuarios_pg()
    for u in usuarios:
        session.execute_write(self.crear_nodo_usuario_neo4j, u[0], u[1], u[2])
    
    # 2. Migrar amistades como relaciones :AMIGO_DE
    amistades = self.obtener_amistades_pg()
    for am in amistades:
        session.execute_write(self.crear_relacion_amistad_neo4j, am[0], am[1])
    
    # 3. Migrar publicaciones como nodos :Publicacion
    publicaciones = self.obtener_publicaciones_pg()
    for pub in publicaciones:
        session.execute_write(self.crear_nodo_publicacion_neo4j, ...)
        session.execute_write(self.crear_relacion_publico_neo4j, ...)
```

**Consultas Cypher ejecutadas**:
```cypher
// Crear nodo de persona
MERGE (p:Persona {id_sql: $id})
SET p.nombre = $nombre, p.email = $email

// Crear relación de amistad
MATCH (p1:Persona {id_sql: $id1})
MATCH (p2:Persona {id_sql: $id2})
MERGE (p1)-[:AMIGO_DE]->(p2)

// Crear nodo de publicación
MERGE (pub:Publicacion {id_sql: $pub_id})
SET pub.texto = $texto, pub.fecha = $fecha

// Crear relación autor-publicación
MATCH (p:Persona {id_sql: $autor_id})
MATCH (pub:Publicacion {id_sql: $pub_id})
MERGE (p)-[:PUBLICO]->(pub)
```

#### **Tarea 4: Consultas de Grafo**
```python
def consultas_grafo(self):
    # Consulta: Recomendar amigos de amigos
    query = """
    MATCH (p:Persona)-[:AMIGO_DE]->(amigo)-[:AMIGO_DE]->(fof)
    WHERE NOT (p)-[:AMIGO_DE]->(fof) AND p <> fof
    RETURN p.nombre AS Usuario, fof.nombre AS Recomendacion_Amigo
    LIMIT 10
    """
    # Ejecuta y muestra resultados
```

**Explicación en consola**:
```
--- EXPLICACIÓN: GRAFOS VS SQL ---
Ventaja de usar grafos para 'amigos de amigos':
En SQL, esta consulta requiere hacer un self-join de la tabla 'amistades' dos veces (A->B->C).
Si la tabla tiene millones de filas, el JOIN es muy costoso (O(N*logN) o peor).
En Neo4j, encontrar amigos de amigos es simplemente recorrer punteros en memoria.
La complejidad depende solo del número de amigos, no del tamaño total de la base de datos (O(k)).
Esto se llama 'Index-Free Adjacency'.
```

---

## 🔍 Consultas de Ejemplo

### **En PostgreSQL** (vía pgAdmin)

```sql
-- Ver todos los usuarios
SELECT * FROM usuarios;

-- Ver el feed de noticias
SELECT * FROM feed_noticias;

-- Crear una nueva amistad
CALL crear_amistad(1, 5);

-- Ver amistades de Ana Garcia
SELECT u1.nombre AS Usuario, u2.nombre AS Amigo
FROM amistades a
JOIN usuarios u1 ON a.usuario_solicitante_id = u1.id_usuario
JOIN usuarios u2 ON a.usuario_receptor_id = u2.id_usuario
WHERE u1.nombre = 'Ana Garcia';

-- Amigos de amigos de Ana Garcia (SQL complejo)
SELECT DISTINCT u3.nombre AS Recomendacion
FROM usuarios u1
JOIN amistades a1 ON u1.id_usuario = a1.usuario_solicitante_id
JOIN amistades a2 ON a1.usuario_receptor_id = a2.usuario_solicitante_id
JOIN usuarios u3 ON a2.usuario_receptor_id = u3.id_usuario
WHERE u1.nombre = 'Ana Garcia'
  AND u3.id_usuario NOT IN (
      SELECT usuario_receptor_id FROM amistades WHERE usuario_solicitante_id = u1.id_usuario
  )
  AND u3.id_usuario <> u1.id_usuario;
```

### **En Neo4j** (vía Neo4j Browser - http://localhost:7475)

```cypher
// Ver el grafo completo de personas
MATCH (p:Persona)-[r:AMIGO_DE]->(amigo) 
RETURN p, r, amigo
LIMIT 100

// Ver personas y sus publicaciones
MATCH (p:Persona)-[r:PUBLICO]->(pub:Publicacion)
RETURN p, r, pub
LIMIT 50

// Encontrar amigos de Ana Garcia
MATCH (p:Persona {nombre: 'Ana Garcia'})-[:AMIGO_DE]->(amigo)
RETURN amigo.nombre AS Amigo

// Recomendar amigos (amigos de amigos)
MATCH (yo:Persona {nombre: 'Ana Garcia'})-[:AMIGO_DE]->(amigo)-[:AMIGO_DE]->(recomendacion)
WHERE NOT (yo)-[:AMIGO_DE]->(recomendacion) AND yo <> recomendacion
RETURN DISTINCT recomendacion.nombre AS Recomendacion

// Contar cuántos amigos tiene cada persona
MATCH (p:Persona)-[:AMIGO_DE]->(amigo)
RETURN p.nombre AS Persona, COUNT(amigo) AS CantidadAmigos
ORDER BY CantidadAmigos DESC

// Encontrar las publicaciones de los amigos de Ana
MATCH (yo:Persona {nombre: 'Ana Garcia'})-[:AMIGO_DE]->(amigo)-[:PUBLICO]->(pub)
RETURN amigo.nombre AS Amigo, pub.texto AS Publicacion

// Encontrar caminos de amistad entre dos personas
MATCH path = shortestPath(
  (p1:Persona {nombre: 'Ana Garcia'})-[:AMIGO_DE*]-(p2:Persona {nombre: 'Lionel Messi'})
)
RETURN path
```

---

## 🎓 Conceptos Demostrados

### **1. Integridad Referencial**
- **Foreign Keys**: Aseguran que no existan publicaciones de usuarios inexistentes
- **ON DELETE CASCADE**: Si se elimina un usuario, se eliminan automáticamente sus publicaciones y comentarios
- **CHECK Constraints**: Previenen lógica inválida (ej: auto-amistades)

### **2. Normalización**
- Tablas en 3FN para evitar redundancia
- Relación muchos-a-muchos para amistades
- Separación clara de entidades

### **3. Arquitectura Políglota**
- **PostgreSQL**: Datos transaccionales con ACID (usuarios, posts)
- **Neo4j**: Consultas de grafos (relaciones complejas)
- **Python**: Capa de integración y ETL

### **4. Index-Free Adjacency (Neo4j)**

**En SQL** (para "amigos de amigos"):
```sql
SELECT DISTINCT u3.nombre
FROM amistades a1
JOIN amistades a2 ON a1.usuario_receptor_id = a2.usuario_solicitante_id
JOIN usuarios u3 ON a2.usuario_receptor_id = u3.id_usuario
WHERE a1.usuario_solicitante_id = 1
-- Complejidad: O(N * log N) con índices, O(N²) sin índices
-- Requiere leer toda la tabla de amistades y hacer JOINs costosos
```

**En Neo4j** (mismo problema):
```cypher
MATCH (p:Persona {id_sql: 1})-[:AMIGO_DE]->(amigo)-[:AMIGO_DE]->(fof)
WHERE NOT (p)-[:AMIGO_DE]->(fof) AND p <> fof
RETURN fof.nombre
-- Complejidad: O(k) donde k = número promedio de amigos
-- Solo recorre punteros en memoria desde el nodo inicial
```

**Ventaja**: Neo4j almacena punteros directos entre nodos relacionados. No necesita índices para recorrer relaciones, solo sigue los punteros.

---

## 🛠️ Comandos Útiles

### **Gestión de Contenedores**

```powershell
# Ver contenedores en ejecución
docker ps

# Ver logs de un contenedor específico
docker logs proyecto_python
docker logs proyecto_sql
docker logs proyecto_neo4j

# Ver logs en tiempo real
docker logs -f proyecto_python

# Detener todos los servicios
docker compose down

# Detener y eliminar volúmenes (reinicio completo)
docker compose down -v

# Reiniciar un servicio específico
docker compose restart app_python

# Ejecutar comandos dentro de un contenedor
docker exec -it proyecto_sql psql -U admin -d red_social_db
docker exec -it proyecto_neo4j cypher-shell -u neo4j -p password123
```

### **Consultas SQL Directas**

```powershell
# Conectar a PostgreSQL desde la terminal
docker exec -it proyecto_sql psql -U admin -d red_social_db

# Dentro de psql:
\dt              # Listar tablas
\d usuarios      # Describir tabla usuarios
SELECT * FROM usuarios LIMIT 5;
```

### **Consultas Neo4j Directas**

```powershell
# Conectar a Neo4j desde la terminal
docker exec -it proyecto_neo4j cypher-shell -u neo4j -p password123

# Dentro de cypher-shell:
MATCH (n) RETURN count(n);  # Contar nodos
MATCH (p:Persona) RETURN p.nombre LIMIT 5;
```

---

## 🐛 Solución de Problemas

### **Error: "Puerto 5432 ya en uso"**
Tienes PostgreSQL instalado localmente en tu máquina.

**Solución**:
```powershell
# Opción 1: Detener PostgreSQL local
# Windows: Servicios → PostgreSQL → Detener

# Opción 2: Cambiar el puerto en docker-compose.yml
# Modifica: "5433:5432" en lugar de "5432:5432"
```

### **Error: "No se puede conectar a Neo4j"**
Neo4j tarda más en iniciar que PostgreSQL.

**Solución**:
- Espera 1-2 minutos después de `docker compose up`
- Verifica logs: `docker logs proyecto_neo4j`
- Busca el mensaje "Started." en los logs

### **Error: "Python no encuentra data.json"**
El volumen no está montado correctamente.

**Solución**:
```powershell
# Verificar docker-compose.yml tenga:
# volumes:
#   - ./python:/app

# Reiniciar con rebuild
docker compose down
docker compose up --build
```

### **Error: "psycopg2.OperationalError: FATAL: database 'red_social_db' does not exist"**
El script de inicialización no se ejecutó.

**Solución**:
```powershell
# Eliminar volúmenes y reiniciar
docker compose down -v
docker compose up --build
```

### **Neo4j pide cambiar contraseña**
En la primera conexión, Neo4j requiere cambiar la contraseña.

**Solución**:
- Usuario: `neo4j`
- Contraseña actual: `password123`
- Nueva contraseña: `password123` (puedes mantener la misma)

### **Reiniciar TODO desde cero**
```powershell
# Detener todo y eliminar volúmenes
docker compose down -v

# Eliminar imágenes (opcional)
docker rmi proyecto-final-base-de-datos-2-app_python

# Reconstruir y levantar
docker compose up --build
```

---

## 📊 Estructura de Datos

### **PostgreSQL**

```
usuarios (31 registros)
├── id_usuario (PK)
├── nombre
├── email (UNIQUE)
└── pais

publicaciones (9 registros)
├── id_publicacion (PK)
├── texto_contenido
├── autor_id (FK → usuarios)
└── fecha_creacion

comentarios
├── id_comentario (PK)
├── usuario_id (FK → usuarios)
├── publicacion_id (FK → publicaciones)
├── texto
└── fecha_creacion

amistades (22 registros)
├── id_amistad (PK)
├── usuario_solicitante_id (FK → usuarios)
├── usuario_receptor_id (FK → usuarios)
├── estado ('ACEPTADA')
└── fecha_creacion
```

### **Neo4j**

```
(:Persona) - 31 nodos
├── id_sql
├── nombre
└── email

(:Publicacion) - 9 nodos
├── id_sql
├── texto
└── fecha

Relaciones:
- [:AMIGO_DE] - 22 relaciones entre personas
- [:PUBLICO] - 9 relaciones de personas a publicaciones
```

---

## 📚 Referencias Técnicas

- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Neo4j Cypher Manual](https://neo4j.com/docs/cypher-manual/current/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [psycopg2 Documentation](https://www.psycopg.org/docs/)
- [Neo4j Python Driver](https://neo4j.com/docs/python-manual/current/)
- [pgAdmin Documentation](https://www.pgadmin.org/docs/)

---

## 👥 Autor

Proyecto desarrollado para el curso de Base de Datos 2.

**Fecha**: Diciembre 2025

---

## 📝 Notas Finales

### **¿Por qué usar Docker?**
- **Portabilidad**: Funciona igual en Windows, Mac y Linux
- **Aislamiento**: No interfiere con software instalado en tu máquina
- **Reproducibilidad**: Cualquiera puede ejecutar el proyecto con un solo comando
- **Limpieza**: Se puede eliminar todo con `docker compose down -v`

### **¿Por qué PostgreSQL + Neo4j?**
- **PostgreSQL**: Excelente para datos estructurados con ACID
- **Neo4j**: Excelente para consultas de relaciones complejas
- **Mejor de ambos mundos**: Cada base de datos hace lo que mejor sabe hacer

### **Próximos Pasos Sugeridos**
1. Agregar más datos de ejemplo en `data.json`
2. Crear más consultas complejas en Neo4j
3. Implementar una API REST con Flask/FastAPI
4. Agregar un frontend con React/Vue
5. Implementar más procedimientos almacenados en PostgreSQL
6. Crear índices en PostgreSQL para optimización

---

¡Proyecto listo para ejecutar! 🚀
