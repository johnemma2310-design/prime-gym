-- CONSULTAS PAPU
-- Todos los clientes registrados
SELECT usuario_id, nombre, email, telefono, ciudad, cedula,
       CAST(fecha_registro AS VARCHAR(20)) AS fecha_registro
FROM Usuarios
WHERE rol = 'cliente'
ORDER BY fecha_registro DESC;

-- Cuantos clientes hay en total
SELECT COUNT(*) AS total_clientes
FROM Usuarios
WHERE rol = 'cliente';

-- Clientes registrados este mes
SELECT nombre, email, CAST(fecha_registro AS VARCHAR(20)) AS fecha_registro
FROM Usuarios
WHERE rol = 'cliente'
AND MONTH(fecha_registro) = MONTH(GETDATE())
AND YEAR(fecha_registro)  = YEAR(GETDATE());

-- Todos los administradores
SELECT usuario_id, nombre, email,
       CAST(fecha_registro AS VARCHAR(20)) AS fecha_registro
FROM Usuarios
WHERE rol = 'admin'
ORDER BY fecha_registro;

-- Cuantos admins hay
SELECT COUNT(*) AS total_admins
FROM Usuarios
WHERE rol = 'admin';

-- Todos los usuarios con su rol
SELECT usuario_id, nombre, email, rol,
       CAST(fecha_registro AS VARCHAR(20)) AS fecha_registro
FROM Usuarios
ORDER BY rol, nombre;

-- Usuarios activos vs inactivos
SELECT activo,
       COUNT(*) AS cantidad
FROM Usuarios
GROUP BY activo;

-- Buscar un usuario por email
SELECT usuario_id, nombre, email, rol, telefono, ciudad
FROM Usuarios
WHERE email = 'admin@prime.com';

-- Todos los planes disponibles
SELECT membresia_id, nombre, duracion_dias, precio,
       descripcion
FROM Membresias
ORDER BY precio;

-- Plan mas barato y mas caro
SELECT MIN(precio) AS precio_minimo,
       MAX(precio) AS precio_maximo
FROM Membresias;

-- Cuantas veces se ha comprado cada plan
SELECT m.nombre,
       COUNT(i.inscripcion_id) AS veces_comprado,
       SUM(i.total_pagado)     AS dinero_generado
FROM Membresias m
LEFT JOIN Inscripciones i ON i.membresia_id = m.membresia_id
GROUP BY m.nombre
ORDER BY veces_comprado DESC;

-- Todas las inscripciones activas con datos del cliente y plan
SELECT i.inscripcion_id,
       u.nombre        AS cliente,
       m.nombre        AS plan,
       CAST(i.fecha_inicio AS VARCHAR(10)) AS inicio,
       CAST(i.fecha_fin   AS VARCHAR(10)) AS fin,
       i.estado,
       i.total_pagado
FROM Inscripciones i
JOIN Usuarios   u ON u.usuario_id   = i.usuario_id
JOIN Membresias m ON m.membresia_id = i.membresia_id
WHERE i.estado = 'Activa'
ORDER BY i.fecha_inicio DESC;

-- Total de dinero recaudado
SELECT SUM(total_pagado) AS total_recaudado
FROM Inscripciones
WHERE estado = 'Activa';

-- Inscripciones canceladas
SELECT u.nombre AS cliente,
       m.nombre AS plan,
       CAST(i.fecha_inicio AS VARCHAR(10)) AS inicio,
       i.total_pagado
FROM Inscripciones i
JOIN Usuarios   u ON u.usuario_id   = i.usuario_id
JOIN Membresias m ON m.membresia_id = i.membresia_id
WHERE i.estado = 'Cancelada'
ORDER BY i.fecha_inicio DESC;

-- Inscripciones por mes
SELECT MONTH(fecha_inicio) AS mes,
       COUNT(*)            AS cantidad,
       SUM(total_pagado)   AS recaudado
FROM Inscripciones
GROUP BY MONTH(fecha_inicio)
ORDER BY mes;

-- Todos los entrenadores activos
SELECT empleado_id, nombre, especialidad,
       experiencia_anos, telefono, sede
FROM Empleados
WHERE cargo  = 'Entrenador'
AND   activo = 1
ORDER BY nombre;

-- Todos los empleados con su cargo
SELECT empleado_id, nombre, cargo,
       especialidad, salario, sede
FROM Empleados
ORDER BY cargo, nombre;

-- Entrenador con mas experiencia
SELECT TOP 1 nombre, especialidad, experiencia_anos, sede
FROM Empleados
WHERE cargo = 'Entrenador'
ORDER BY experiencia_anos DESC;

-- Salario promedio de entrenadores
SELECT AVG(salario) AS salario_promedio
FROM Empleados
WHERE cargo = 'Entrenador';

-- Entrenadores por sede
SELECT sede,
       COUNT(*) AS cantidad_entrenadores
FROM Empleados
WHERE cargo = 'Entrenador'
GROUP BY sede
ORDER BY sede;

-- Todas las clases con su entrenador
SELECT cl.clase_id, cl.nombre AS clase,
       e.nombre  AS entrenador,
       cl.dia, cl.hora,
       cl.capacidad_max, cl.precio
FROM Clases cl
JOIN Empleados e ON e.empleado_id = cl.empleado_id
ORDER BY cl.dia, cl.hora;

-- Clases por dia de la semana
SELECT dia,
       COUNT(*) AS cantidad_clases
FROM Clases
GROUP BY dia
ORDER BY dia;

-- Clases gratuitas
SELECT cl.nombre AS clase,
       e.nombre  AS entrenador,
       cl.dia, cl.hora
FROM Clases cl
JOIN Empleados e ON e.empleado_id = cl.empleado_id
WHERE cl.precio = 0
ORDER BY cl.dia;

-- Cuantos usuarios hay en cada clase
SELECT cl.nombre AS clase,
       e.nombre  AS entrenador,
       COUNT(ic.id) AS inscritos,
       cl.capacidad_max
FROM Clases cl
JOIN Empleados e ON e.empleado_id = cl.empleado_id
LEFT JOIN InscripcionesClases ic ON ic.clase_id = cl.clase_id
GROUP BY cl.nombre, e.nombre, cl.capacidad_max
ORDER BY inscritos DESC;