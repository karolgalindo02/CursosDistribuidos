CREATE TABLE cursos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(120) NOT NULL,
    docente VARCHAR(100) NOT NULL,
    horario VARCHAR(80) NOT NULL,
    cupos_disponibles INTEGER NOT NULL CHECK (cupos_disponibles >= 0)
);

CREATE TABLE inscripciones (
    id UUID PRIMARY KEY,
    curso_id INTEGER NOT NULL REFERENCES cursos(id),
    codigo_estudiante VARCHAR(30) NOT NULL,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO cursos (nombre, docente, horario, cupos_disponibles) VALUES
('Arquitectura Cloud', 'Ing.Carlos Mendez', 'Martes 18:00 - 21:00', 3),
('Analitica de Datos', 'Ing. Laura Gomez', 'Jueves 18:00 - 21:00', 2),
('Seguridad Informatica', 'Ing. Andres Rojas', 'Sabado 08:00 - 11:00', 0),
('Estandares de Desarrollo Web', 'Ing. Marcela Torres', 'Lunes 13:00 - 15:00', 4);
