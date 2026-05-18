CREATE DATABASE primeGymDB;
GO
USE primeGymDB;
GO

CREATE TABLE Empleados (
    empleado_id   INT IDENTITY(1,1) PRIMARY KEY,
    nombre        VARCHAR(100) NOT NULL,
    cargo         VARCHAR(60)  NOT NULL,
    especialidad  VARCHAR(100),
    salario       DECIMAL(10,2) NOT NULL,
    telefono      VARCHAR(20),
    fecha_ingreso DATE NOT NULL DEFAULT GETDATE()
);

CREATE TABLE Membresias (
    membresia_id  INT IDENTITY(1,1) PRIMARY KEY,
    nombre        VARCHAR(80)   NOT NULL,
    duracion_dias INT           NOT NULL,
    precio        DECIMAL(10,2) NOT NULL,
    descripcion   VARCHAR(200)
);

CREATE TABLE Clientes (
    cliente_id     INT IDENTITY(1,1) PRIMARY KEY,
    nombre         VARCHAR(100) NOT NULL,
    email          VARCHAR(120) UNIQUE,
    telefono       VARCHAR(20),
    fecha_nac      DATE,
    ciudad         VARCHAR(60),
    fecha_registro DATE NOT NULL DEFAULT GETDATE()
);

CREATE TABLE Inscripciones (
    inscripcion_id INT IDENTITY(1,1) PRIMARY KEY,
    cliente_id     INT NOT NULL,
    membresia_id   INT NOT NULL,
    empleado_id    INT NOT NULL,
    fecha_inicio   DATE NOT NULL DEFAULT GETDATE(),
    fecha_fin      DATE NOT NULL,
    estado         VARCHAR(20) NOT NULL DEFAULT 'Activa',
    total_pagado   DECIMAL(10,2) NOT NULL,
    CONSTRAINT FK_Ins_Cliente   FOREIGN KEY (cliente_id)   REFERENCES Clientes(cliente_id)   ON UPDATE CASCADE ON DELETE NO ACTION,
    CONSTRAINT FK_Ins_Membresia FOREIGN KEY (membresia_id) REFERENCES Membresias(membresia_id) ON UPDATE CASCADE ON DELETE NO ACTION,
    CONSTRAINT FK_Ins_Empleado  FOREIGN KEY (empleado_id)  REFERENCES Empleados(empleado_id)  ON UPDATE CASCADE ON DELETE NO ACTION
);

CREATE TABLE Clases (
    clase_id      INT IDENTITY(1,1) PRIMARY KEY,
    nombre        VARCHAR(100) NOT NULL,
    empleado_id   INT NOT NULL,
    cliente_id    INT NOT NULL,
    horario       VARCHAR(60)  NOT NULL,
    capacidad_max INT NOT NULL DEFAULT 20,
    fecha         DATE NOT NULL DEFAULT GETDATE(),
    CONSTRAINT FK_Clase_Emp FOREIGN KEY (empleado_id) REFERENCES Empleados(empleado_id) ON UPDATE CASCADE ON DELETE NO ACTION,
    CONSTRAINT FK_Clase_Cli FOREIGN KEY (cliente_id)  REFERENCES Clientes(cliente_id)  ON UPDATE CASCADE ON DELETE NO ACTION
);

INSERT INTO Empleados (nombre, cargo, especialidad, salario, telefono) VALUES
('Carlos Mendoza', 'Entrenador',    'Musculacion y fuerza', 2500000, '3101234567'),
('Laura Rios',     'Entrenador',    'Yoga y flexibilidad',  2300000, '3119876543'),
('Pedro Suarez',   'Entrenador',    'Spinning y cardio',    2200000, '3125551234'),
('Ana Gomez',      'Recepcionista', NULL,                   1800000, '3134445566'),
('Miguel Torres',  'Administrador', 'Gestion deportiva',    3500000, '3141237890');

INSERT INTO Membresias (nombre, duracion_dias, precio, descripcion) VALUES
('Mensual',    30,  80000,  'Acceso completo por 1 mes'),
('Trimestral', 90,  210000, 'Acceso completo por 3 meses'),
('Semestral',  180, 380000, 'Acceso completo por 6 meses'),
('Anual',      365, 700000, 'Acceso completo por 1 anio'),
('Estudiante', 30,  55000,  'Plan especial estudiantes');

INSERT INTO Clientes (nombre, email, telefono, fecha_nac, ciudad) VALUES
('Ediso',       'ediso@email.com',  '3001112233', '1995-04-12', 'Medellin'),
('Juan',        'juan@email.com',   '3012223344', '1998-07-25', 'Medellin'),
('Andres',      'andres@email.com', '3023334455', '1990-11-03', 'Medellin'),
('Chipi Chipi', 'chipi@email.com',  '3034445566', '2000-02-18', 'Medellin'),
('Luis Diaz',   'luis@email.com',   '3045556677', '1988-09-30', 'Medellin');

INSERT INTO Inscripciones (cliente_id, membresia_id, empleado_id, fecha_inicio, fecha_fin, estado, total_pagado) VALUES
(1, 1, 4, '2025-05-01', '2025-05-31', 'Activa', 80000),
(2, 2, 4, '2025-04-01', '2025-06-30', 'Activa', 210000),
(3, 4, 4, '2025-01-01', '2025-12-31', 'Activa', 700000),
(4, 5, 4, '2025-05-01', '2025-05-31', 'Activa', 55000),
(5, 3, 4, '2025-03-01', '2025-08-31', 'Activa', 380000);

INSERT INTO Clases (nombre, empleado_id, cliente_id, horario, capacidad_max, fecha) VALUES
('Spinning',    3, 1, 'Lunes y Miercoles 6am', 15, '2025-05-12'),
('Yoga',        2, 2, 'Martes y Jueves 8am',   12, '2025-05-12'),
('Musculacion', 1, 3, 'Lunes a Viernes 5pm',   20, '2025-05-12'),
('Zumba',       2, 4, 'Sabados 10am',          25, '2025-05-12'),
('CrossFit',    1, 5, 'Martes y Jueves 6pm',   10, '2025-05-12');

SELECT * FROM Clientes;

USE primeGymDB;

-- Tabla de usuarios Clientes/Administradores)
CREATE TABLE Usuarios (
    usuario_id    INT IDENTITY(1,1) PRIMARY KEY,
    nombre        VARCHAR(100) NOT NULL,
    email         VARCHAR(120) NOT NULL UNIQUE,
    contrasena    VARCHAR(255) NOT NULL, 
    rol           VARCHAR(20) NOT NULL DEFAULT 'cliente',  -- 'cliente' o 'admin'
    foto_perfil   VARCHAR(255),
    telefono      VARCHAR(20),
    cedula        VARCHAR(20),
    fecha_nac     DATE,
    ciudad        VARCHAR(60),
    fecha_registro DATETIME NOT NULL DEFAULT GETDATE(),
    activo        BIT NOT NULL DEFAULT 1  -- 1=activo, 0=bloqueado
);

-- Conectar usuario con su membresia
ALTER TABLE Inscripciones ADD usuario_id INT;
ALTER TABLE Inscripciones ADD CONSTRAINT FK_Ins_Usuario
    FOREIGN KEY (usuario_id) REFERENCES Usuarios(usuario_id)
    ON UPDATE CASCADE ON DELETE NO ACTION;

--  Admin por defecto
INSERT INTO Usuarios (nombre, email, contrasena, rol)
VALUES ('Admin PRIME', 'admin@prime.com', 'admin123', 'admin');



USE primeGymDB;

-- PERFIL DEL ENTRENADOR: experiencia, descripcion, foto, video
ALTER TABLE Empleados ADD experiencia_anos INT;
ALTER TABLE Empleados ADD descripcion      VARCHAR(500);
ALTER TABLE Empleados ADD foto_perfil      VARCHAR(255);
ALTER TABLE Empleados ADD video_youtube    VARCHAR(255);
ALTER TABLE Empleados ADD activo           BIT NOT NULL DEFAULT 1;

-- COMENTARIOS DE LOS TEACHERS
CREATE TABLE Comentarios (
    comentario_id  INT IDENTITY(1,1) PRIMARY KEY,
    empleado_id    INT NOT NULL,
    usuario_id     INT NOT NULL,
    comentario     VARCHAR(500) NOT NULL,
    calificacion   INT NOT NULL,  -- del 1 al 5 estrellas
    fecha          DATETIME NOT NULL DEFAULT GETDATE(),
    CONSTRAINT FK_Com_Empleado FOREIGN KEY (empleado_id)
        REFERENCES Empleados(empleado_id)
        ON UPDATE CASCADE ON DELETE NO ACTION,
    CONSTRAINT FK_Com_Usuario FOREIGN KEY (usuario_id)
        REFERENCES Usuarios(usuario_id)
        ON UPDATE CASCADE ON DELETE NO ACTION
);

SELECT @@SERVERNAME;

USE primeGymDB;

SELECT * FROM Usuarios;

DELETE FROM Usuarios WHERE email='admin@prime.com';

USE primeGymDB;

INSERT INTO Usuarios (nombre, email, contrasena, rol)
VALUES ('Admin PRIME', 'admin@prime.com', 
'scrypt:32768:8:1$K02UASlDjTfqYwpr$96962ce6bbe5dd690b34679d8ccd3cca404f4c8c3a793f99d3ad7fbbfbcfd2650c4289f07baaa5698b4c4b261763eae4a65c72a3c0e85b323e3f4fd31d14b2ad',
'admin');

ALTER TABLE Usuarios ADD reset_token VARCHAR(100);

SELECT usuario_id, nombre, foto_perfil FROM Usuarios WHERE usuario_id=5;

SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS 
WHERE TABLE_NAME = 'Inscripciones';

SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS 
WHERE TABLE_NAME = 'Clientes';
ALTER TABLE Clientes ADD cedula VARCHAR(20);

DELETE FROM Inscripciones WHERE usuario_id = (SELECT usuario_id FROM Usuarios WHERE email='johnemma2310@gmail.com');
DELETE FROM Clientes WHERE email='johnemma2310@gmail.com';
DELETE FROM Usuarios WHERE email='johnemma2310@gmail.com';



UPDATE Membresias SET nombre='Prime Estandar' WHERE nombre='Mensual';
UPDATE Membresias SET nombre='Prime Pro'      WHERE nombre='Trimestral';
UPDATE Membresias SET nombre='Prime Student'  WHERE nombre='Estudiante';


ALTER TABLE Empleados ADD cedula VARCHAR(20);

SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES;

ALTER TABLE Empleados ADD sede VARCHAR(60);

USE primeGymDB;

CREATE TABLE Resenas (
    resena_id    INT IDENTITY(1,1) PRIMARY KEY,
    nombre       VARCHAR(100) NOT NULL,
    texto        VARCHAR(500) NOT NULL,
    foto         VARCHAR(255),
    video_youtube VARCHAR(255),
    activa       BIT NOT NULL DEFAULT 1,
    fecha        DATETIME NOT NULL DEFAULT GETDATE()
);

USE primeGymDB;
ALTER TABLE Comentarios ADD foto_antes VARCHAR(255);
ALTER TABLE Comentarios ADD foto_despues VARCHAR(255);

ALTER TABLE Resenas ADD usuario_id INT;
ALTER TABLE Resenas ADD foto_antes VARCHAR(255);
ALTER TABLE Resenas ADD foto_despues VARCHAR(255);

USE primeGymDB;
ALTER TABLE Inscripciones ALTER COLUMN empleado_id INT NULL;

USE primeGymDB;

-- Agregar columnas que faltan en Clases
ALTER TABLE Clases ADD descripcion VARCHAR(300);
ALTER TABLE Clases ADD precio DECIMAL(10,2) DEFAULT 0;
ALTER TABLE Clases ADD dia VARCHAR(20);  -- Lunes, Martes, etc
ALTER TABLE Clases ADD hora VARCHAR(10); -- 6:00am, 7:00pm, etc

-- Tabla para inscripciones a clases
CREATE TABLE InscripcionesClases (
    id             INT IDENTITY(1,1) PRIMARY KEY,
    usuario_id     INT NOT NULL,
    clase_id       INT NOT NULL,
    fecha_inscripcion DATETIME NOT NULL DEFAULT GETDATE(),
    CONSTRAINT FK_IC_Usuario FOREIGN KEY (usuario_id)
        REFERENCES Usuarios(usuario_id)
        ON UPDATE CASCADE ON DELETE NO ACTION,
    CONSTRAINT FK_IC_Clase FOREIGN KEY (clase_id)
        REFERENCES Clases(clase_id)
        ON UPDATE CASCADE ON DELETE NO ACTION
);