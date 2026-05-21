-- =============================================
-- PRIME GYM - Base de datos completa
-- =============================================

CREATE DATABASE primeGymDB;
GO

USE primeGymDB;
GO

-- Empleados
CREATE TABLE Empleados (
    empleado_id   INT IDENTITY(1,1) PRIMARY KEY,
    nombre        VARCHAR(100) NOT NULL,
    cargo         VARCHAR(60)  NOT NULL,
    especialidad  VARCHAR(100),
    salario       DECIMAL(10,2) NOT NULL,
    telefono      VARCHAR(20),
    fecha_ingreso DATE NOT NULL DEFAULT GETDATE(),
    experiencia_anos INT,
    descripcion   VARCHAR(500),
    foto_perfil   VARCHAR(255),
    video_youtube VARCHAR(255),
    activo        BIT NOT NULL DEFAULT 1,
    cedula        VARCHAR(20),
    sede          VARCHAR(60)
);
GO

-- Membresias
CREATE TABLE Membresias (
    membresia_id  INT IDENTITY(1,1) PRIMARY KEY,
    nombre        VARCHAR(80)   NOT NULL,
    duracion_dias INT           NOT NULL,
    precio        DECIMAL(10,2) NOT NULL,
    descripcion   VARCHAR(200)
);
GO

-- Clientes
CREATE TABLE Clientes (
    cliente_id     INT IDENTITY(1,1) PRIMARY KEY,
    nombre         VARCHAR(100) NOT NULL,
    email          VARCHAR(120) UNIQUE,
    telefono       VARCHAR(20),
    fecha_nac      DATE,
    ciudad         VARCHAR(60),
    fecha_registro DATE NOT NULL DEFAULT GETDATE(),
    cedula         VARCHAR(20)
);
GO

-- Usuarios
CREATE TABLE Usuarios (
    usuario_id     INT IDENTITY(1,1) PRIMARY KEY,
    nombre         VARCHAR(100) NOT NULL,
    email          VARCHAR(120) NOT NULL UNIQUE,
    contrasena     VARCHAR(255) NOT NULL,
    rol            VARCHAR(20)  NOT NULL DEFAULT 'cliente',
    foto_perfil    VARCHAR(255),
    telefono       VARCHAR(20),
    cedula         VARCHAR(20),
    fecha_nac      DATE,
    ciudad         VARCHAR(60),
    fecha_registro DATETIME NOT NULL DEFAULT GETDATE(),
    activo         BIT NOT NULL DEFAULT 1,
    reset_token    VARCHAR(100)
);
GO

-- Inscripciones
CREATE TABLE Inscripciones (
    inscripcion_id INT IDENTITY(1,1) PRIMARY KEY,
    cliente_id     INT,
    membresia_id   INT NOT NULL,
    empleado_id    INT,
    usuario_id     INT,
    fecha_inicio   DATE NOT NULL DEFAULT GETDATE(),
    fecha_fin      DATE NOT NULL,
    estado         VARCHAR(20) NOT NULL DEFAULT 'Activa',
    total_pagado   DECIMAL(10,2) NOT NULL,
    CONSTRAINT FK_Ins_Cliente   FOREIGN KEY (cliente_id)
        REFERENCES Clientes(cliente_id)   ON UPDATE CASCADE ON DELETE NO ACTION,
    CONSTRAINT FK_Ins_Membresia FOREIGN KEY (membresia_id)
        REFERENCES Membresias(membresia_id) ON UPDATE CASCADE ON DELETE NO ACTION,
    CONSTRAINT FK_Ins_Empleado  FOREIGN KEY (empleado_id)
        REFERENCES Empleados(empleado_id)  ON UPDATE CASCADE ON DELETE NO ACTION,
    CONSTRAINT FK_Ins_Usuario   FOREIGN KEY (usuario_id)
        REFERENCES Usuarios(usuario_id)   ON UPDATE CASCADE ON DELETE NO ACTION
);
GO

-- Clases
CREATE TABLE Clases (
    clase_id      INT IDENTITY(1,1) PRIMARY KEY,
    nombre        VARCHAR(100) NOT NULL,
    empleado_id   INT NOT NULL,
    cliente_id    INT,
    horario       VARCHAR(60)  NOT NULL,
    capacidad_max INT NOT NULL DEFAULT 20,
    fecha         DATE NOT NULL DEFAULT GETDATE(),
    descripcion   VARCHAR(300),
    precio        DECIMAL(10,2) DEFAULT 0,
    dia           VARCHAR(20),
    hora          VARCHAR(10),
    CONSTRAINT FK_Clase_Emp FOREIGN KEY (empleado_id)
        REFERENCES Empleados(empleado_id) ON UPDATE CASCADE ON DELETE NO ACTION,
    CONSTRAINT FK_Clase_Cli FOREIGN KEY (cliente_id)
        REFERENCES Clientes(cliente_id)  ON UPDATE CASCADE ON DELETE NO ACTION
);
GO

-- Comentarios
CREATE TABLE Comentarios (
    comentario_id INT IDENTITY(1,1) PRIMARY KEY,
    empleado_id   INT NOT NULL,
    usuario_id    INT NOT NULL,
    comentario    VARCHAR(500) NOT NULL,
    calificacion  INT NOT NULL,
    fecha         DATETIME NOT NULL DEFAULT GETDATE(),
    foto_antes    VARCHAR(255),
    foto_despues  VARCHAR(255),
    CONSTRAINT FK_Com_Empleado FOREIGN KEY (empleado_id)
        REFERENCES Empleados(empleado_id) ON UPDATE CASCADE ON DELETE NO ACTION,
    CONSTRAINT FK_Com_Usuario FOREIGN KEY (usuario_id)
        REFERENCES Usuarios(usuario_id)  ON UPDATE CASCADE ON DELETE NO ACTION
);
GO

-- Resenas
CREATE TABLE Resenas (
    resena_id     INT IDENTITY(1,1) PRIMARY KEY,
    nombre        VARCHAR(100) NOT NULL,
    texto         VARCHAR(500) NOT NULL,
    foto          VARCHAR(255),
    video_youtube VARCHAR(255),
    activa        BIT NOT NULL DEFAULT 1,
    fecha         DATETIME NOT NULL DEFAULT GETDATE(),
    usuario_id    INT,
    foto_antes    VARCHAR(255),
    foto_despues  VARCHAR(255)
);
GO

-- Inscripciones a clases
CREATE TABLE InscripcionesClases (
    id                INT IDENTITY(1,1) PRIMARY KEY,
    usuario_id        INT NOT NULL,
    clase_id          INT NOT NULL,
    fecha_inscripcion DATETIME NOT NULL DEFAULT GETDATE(),
    CONSTRAINT FK_IC_Usuario FOREIGN KEY (usuario_id)
        REFERENCES Usuarios(usuario_id)  ON UPDATE CASCADE ON DELETE NO ACTION,
    CONSTRAINT FK_IC_Clase   FOREIGN KEY (clase_id)
        REFERENCES Clases(clase_id)      ON UPDATE CASCADE ON DELETE NO ACTION
);
GO

-- =============================================
-- Datos iniciales
-- =============================================

-- Membresias
INSERT INTO Membresias (nombre, duracion_dias, precio, descripcion) VALUES
('Prime Estandar', 30,  80000,  'Acceso completo por 1 mes'),
('Prime Pro',      90,  210000, 'Acceso completo por 3 meses'),
('Semestral',      180, 380000, 'Acceso completo por 6 meses'),
('Prime Anual',    365, 700000, 'Acceso completo por 1 anio'),
('Prime Student',  30,  55000,  'Plan especial estudiantes');
GO

-- Empleados
INSERT INTO Empleados (nombre, cargo, especialidad, salario, telefono, experiencia_anos) VALUES
('Marshall Robinson', 'Entrenador',    'Musculacion y fuerza', 2500000, '3101234567', 3),
('Laura Rios',        'Entrenador',    'Yoga y flexibilidad',  2300000, '3119876543', 0),
('Pedro Suarez',      'Entrenador',    'Spinning y cardio',    2200000, '3125551234', 0),
('Ana Gomez',         'Recepcionista', NULL,                   1800000, '3134445566', 0),
('Juan Pablo',        'Entrenador',    'Pilates',              2400000, '3124561234', 4);
GO

-- Admin por defecto
INSERT INTO Usuarios (nombre, email, contrasena, rol)
VALUES ('Admin PRIME', 'admin@prime.com',
'scrypt:32768:8:1$K02UASlDjTfqYwpr$96962ce6bbe5dd690b34679d8ccd3cca404f4c8c3a793f99d3ad7fbbfbcfd2650c4289f07baaa5698b4c4b261763eae4a65c72a3c0e85b323e3f4fd31d14b2ad',
'admin');
GO

USE primeGymDB;
SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS 
WHERE TABLE_NAME = 'Empleados';

USE primeGymDB;
ALTER TABLE Empleados ADD experiencia_anos INT;
ALTER TABLE Empleados ADD descripcion VARCHAR(500);
ALTER TABLE Empleados ADD foto_perfil VARCHAR(255);
ALTER TABLE Empleados ADD video_youtube VARCHAR(255);
ALTER TABLE Empleados ADD activo BIT NOT NULL DEFAULT 1;
ALTER TABLE Empleados ADD sede VARCHAR(60);

-----------------------------------------------
---------------------------------------------
SELECT @@SERVERNAME;
USE primeGymDB;

-- Borrar duplicados y dejar solo los correctos
DELETE FROM Membresias WHERE nombre IN ('Estudiante', 'Mensual', 'Trimestral', 'Anual');

USE primeGymDB;

-- Borrar inscripciones que usan los planes duplicados
DELETE FROM Inscripciones WHERE membresia_id IN (
    SELECT membresia_id FROM Membresias 
    WHERE nombre IN ('Estudiante', 'Mensual', 'Trimestral', 'Anual')
);

-- Ahora borrar los planes duplicados
DELETE FROM Membresias WHERE nombre IN ('Estudiante', 'Mensual', 'Trimestral', 'Anual');

USE primeGymDB;
ALTER TABLE Clases ADD descripcion VARCHAR(300);
ALTER TABLE Clases ADD precio DECIMAL(10,2) DEFAULT 0;
ALTER TABLE Clases ADD dia VARCHAR(20);
ALTER TABLE Clases ADD hora VARCHAR(10);
ALTER TABLE Clases ALTER COLUMN cliente_id INT NULL;

USE primeGymDB;
ALTER TABLE Inscripciones ADD usuario_id INT;
ALTER TABLE Inscripciones ADD CONSTRAINT FK_Ins_Usuario
    FOREIGN KEY (usuario_id) REFERENCES Usuarios(usuario_id)
    ON UPDATE CASCADE ON DELETE NO ACTION;
ALTER TABLE Inscripciones ALTER COLUMN cliente_id INT NULL;
ALTER TABLE Inscripciones ALTER COLUMN empleado_id INT NULL;

USE primeGymDB;

-- Quitar la restriccion de clave foranea de cliente_id
ALTER TABLE Inscripciones DROP CONSTRAINT FK_Ins_Cliente;

-- Hacer cliente_id nullable
ALTER TABLE Inscripciones ALTER COLUMN cliente_id INT NULL;