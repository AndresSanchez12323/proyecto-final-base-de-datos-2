-- =============================================
-- SCRIPT INICIAL: RED SOCIAL (SIN RELACIONES)
-- =============================================
-- Nota: Este script crea las tablas "sucias" y luego las arregla (Fase 1)

-- 1. Tabla de Usuarios
CREATE TABLE usuarios (
    id_usuario SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    fecha_registro DATE DEFAULT CURRENT_DATE,
    pais VARCHAR(50)
);

-- 2. Tabla de Publicaciones (Posts)
CREATE TABLE publicaciones (
    id_publicacion SERIAL PRIMARY KEY,
    texto_contenido TEXT,
    fecha_publicacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    likes_contador INT DEFAULT 0,
    -- Campo huerfano de relación
    autor_id INT NOT NULL
);

-- 3. Tabla de Comentarios
CREATE TABLE comentarios (
    id_comentario SERIAL PRIMARY KEY,
    contenido VARCHAR(255),
    fecha_comentario TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    -- Campos huerfanos de relación
    usuario_id INT NOT NULL,
    publicacion_id INT NOT NULL
);

-- 4. Tabla de Amistades (Relación Muchos a Muchos)
CREATE TABLE amistades (
    id_amistad SERIAL PRIMARY KEY,
    fecha_amistad DATE DEFAULT CURRENT_DATE,
    estado VARCHAR(20), -- Ej: 'ACEPTADA', 'PENDIENTE'
    -- Campos huerfanos de relación
    usuario_solicitante_id INT NOT NULL,
    usuario_receptor_id INT NOT NULL
);

INSERT INTO usuarios (nombre, email, pais) VALUES
('Ana Garcia', 'ana@mail.com', 'Colombia'),
('Carlos Perez', 'carlos@mail.com', 'Mexico'),
('Beatriz Lopez', 'bea@mail.com', 'Argentina'),
('David Ruiz', 'david@mail.com', 'Colombia');

INSERT INTO publicaciones (texto_contenido, autor_id) VALUES
('Hola mundo, este es mi primer post', 1),
('Me encanta el café de Colombia', 2),
('Buscando recomendaciones de libros', 1);

INSERT INTO amistades (usuario_solicitante_id, usuario_receptor_id, estado) VALUES
(1, 2, 'ACEPTADA'), -- Ana es amiga de Carlos
(2, 3, 'ACEPTADA'), -- Carlos es amigo de Beatriz
(3, 4, 'ACEPTADA'); -- Beatriz es amiga de David

-- =============================================
-- FASE 1: Ingeniería y Normalización en SQL
-- =============================================

-- 2. Modifique las tablas (ALTER TABLE) para agregar las restricciones de Llave Foránea (Foreign Keys)
ALTER TABLE publicaciones
ADD CONSTRAINT fk_publicaciones_autor
FOREIGN KEY (autor_id) REFERENCES usuarios(id_usuario);

ALTER TABLE comentarios
ADD CONSTRAINT fk_comentarios_usuario
FOREIGN KEY (usuario_id) REFERENCES usuarios(id_usuario);

ALTER TABLE comentarios
ADD CONSTRAINT fk_comentarios_publicacion
FOREIGN KEY (publicacion_id) REFERENCES publicaciones(id_publicacion);

ALTER TABLE amistades
ADD CONSTRAINT fk_amistades_solicitante
FOREIGN KEY (usuario_solicitante_id) REFERENCES usuarios(id_usuario);

ALTER TABLE amistades
ADD CONSTRAINT fk_amistades_receptor
FOREIGN KEY (usuario_receptor_id) REFERENCES usuarios(id_usuario);

-- 3. Agregue restricciones CHECK para asegurar que un usuario no pueda ser amigo de sí mismo
ALTER TABLE amistades
ADD CONSTRAINT check_no_auto_amistad
CHECK (usuario_solicitante_id <> usuario_receptor_id);

-- =============================================
-- FASE 2: Lógica de Negocio (Stored Procedures & Views)
-- =============================================

-- 1. Procedimiento Almacenado crear_amistad(id1, id2)
CREATE OR REPLACE PROCEDURE crear_amistad(
    p_id1 INT,
    p_id2 INT
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_existe INT;
BEGIN
    -- Verificar si ya existe la amistad (en cualquier dirección)
    SELECT COUNT(*) INTO v_existe
    FROM amistades
    WHERE (usuario_solicitante_id = p_id1 AND usuario_receptor_id = p_id2)
       OR (usuario_solicitante_id = p_id2 AND usuario_receptor_id = p_id1);

    IF v_existe > 0 THEN
        RAISE NOTICE 'La amistad ya existe entre % y %', p_id1, p_id2;
    ELSE
        INSERT INTO amistades (usuario_solicitante_id, usuario_receptor_id, estado)
        VALUES (p_id1, p_id2, 'ACEPTADA');
    END IF;
END;
$$;

-- 2. Vista feed_noticias
CREATE OR REPLACE VIEW feed_noticias AS
SELECT 
    u.nombre AS nombre_usuario,
    p.texto_contenido AS contenido_post,
    p.fecha_publicacion,
    COUNT(c.id_comentario) AS cantidad_comentarios
FROM publicaciones p
JOIN usuarios u ON p.autor_id = u.id_usuario
LEFT JOIN comentarios c ON p.id_publicacion = c.publicacion_id
GROUP BY p.id_publicacion, u.nombre, p.texto_contenido, p.fecha_publicacion
ORDER BY p.fecha_publicacion DESC;
