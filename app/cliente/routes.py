#  Rutas del cliente
from flask import Blueprint, render_template, request, redirect, url_for, session
from app.database import get_connection
from functools import wraps

cliente = Blueprint("cliente", __name__, url_prefix="/cliente")

#  Solo los clientes pueden acceder a estas rutas
def solo_cliente(f):
    @wraps(f)
    def decorador(*args, **kwargs):
        if "usuario_id" not in session:
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorador

#  Perfil del cliente 
@cliente.route("/perfil")
@solo_cliente
def perfil():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT usuario_id, nombre, email, telefono,
                   cedula, ciudad, CAST(fecha_nac AS VARCHAR(10)),
                   foto_perfil
            FROM Usuarios
            WHERE usuario_id=?
        """, session["usuario_id"])
        usuario = cur.fetchone()

        # Membresias activas del cliente
        cur.execute("""
            SELECT m.nombre, m.descripcion,
                   CAST(i.fecha_inicio AS VARCHAR(10)),
                   CAST(i.fecha_fin AS VARCHAR(10)),
                   i.estado, i.total_pagado
            FROM Inscripciones i
            JOIN Membresias m ON m.membresia_id = i.membresia_id
            WHERE i.usuario_id=? AND i.estado='Activa'
        """, session["usuario_id"])
        membresia = cur.fetchone()
        conn.close()
    except Exception as e:
        usuario = None
        membresia = None

    return render_template("cliente/perfil.html",
        usuario=usuario,
        membresia=membresia
    )

#  Ver clases disponibles 
@cliente.route("/clases")
@solo_cliente
def clases():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT cl.nombre, e.nombre, cl.horario,
                   cl.capacidad_max, CAST(cl.fecha AS VARCHAR(10))
            FROM Clases cl
            JOIN Empleados e ON e.empleado_id = cl.empleado_id
            ORDER BY cl.nombre
        """)
        clases = cur.fetchall()
        conn.close()
    except:
        clases = []

    return render_template("cliente/clases.html", clases=clases)

#  Ver entrenadores 
@cliente.route("/entrenadores")
@solo_cliente
def entrenadores():
    try:
        conn = get_connection(); cur = conn.cursor()

        # Trae los entrenadores con su info
        cur.execute("""
            SELECT empleado_id, nombre, especialidad,
                   experiencia_anos, descripcion,
                   foto_perfil, video_youtube
            FROM Empleados
            WHERE cargo='Entrenador' AND activo=1
            ORDER BY nombre
        """)
        entrenadores = cur.fetchall()

        # Trae los comentarios de cada entrenador
        cur.execute("""
            SELECT c.empleado_id, u.nombre,
                   c.comentario, c.calificacion,
                   CAST(c.fecha AS VARCHAR(10))
            FROM Comentarios c
            JOIN Usuarios u ON u.usuario_id = c.usuario_id
            ORDER BY c.fecha DESC
        """)
        comentarios = cur.fetchall()
        conn.close()
    except:
        entrenadores = []
        comentarios  = []

    return render_template("cliente/entrenadores.html",
        entrenadores=entrenadores,
        comentarios=comentarios
    )

#  Comentarios de los Teacher
@cliente.route("/comentar/<int:empleado_id>", methods=["POST"])
@solo_cliente
def comentar(empleado_id):
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            INSERT INTO Comentarios
                (empleado_id, usuario_id, comentario, calificacion)
            VALUES (?,?,?,?)
        """, empleado_id,
            session["usuario_id"],
            request.form["comentario"],
            int(request.form["calificacion"]))
        conn.commit(); conn.close()
    except:
        pass
    return redirect(url_for("cliente.entrenadores"))

#  Ver sedes
@cliente.route("/sedes")
@solo_cliente
def sedes():
    # Sedes Fijas
    sedes = [
        {
            "nombre":    "PRIME Gym - El Poblado",
            "direccion": "Calle 10 #43E-31, El Poblado, Medellin",
            "telefono":  "604 311 2233",
            "horario":   "Lunes a Viernes 5am - 10pm | Sabados 6am - 8pm",
            "mapa":      "https://maps.google.com/?q=El+Poblado+Medellin",
            "foto":      "sedes/poblado.jpg"
        },
        {
            "nombre":    "PRIME Gym - Laureles",
            "direccion": "Circular 73 #39-15, Laureles, Medellin",
            "telefono":  "604 322 4455",
            "horario":   "Lunes a Viernes 5am - 10pm | Sabados 6am - 8pm",
            "mapa":      "https://maps.google.com/?q=Laureles+Medellin",
            "foto":      "sedes/laureles.jpg"
        },
        {
            "nombre":    "PRIME Gym - Bello",
            "direccion": "Calle 50 #48-20, Centro, Bello",
            "telefono":  "604 333 6677",
            "horario":   "Lunes a Viernes 5am - 10pm | Sabados 6am - 8pm",
            "mapa":      "https://maps.google.com/?q=Bello+Antioquia",
            "foto":      "sedes/bello.jpg"
        },
    ]
    return render_template("cliente/sedes.html", sedes=sedes)

#  Ver membresias disponibles y comprar
@cliente.route("/membresias")
@solo_cliente
def membresias():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT membresia_id, nombre, duracion_dias,
                   precio, descripcion
            FROM Membresias
            ORDER BY precio
        """)
        membresias = cur.fetchall()
        conn.close()
    except:
        membresias = []

    return render_template("cliente/membresias.html",
        membresias=membresias
    )

#  Comprar membresia 
@cliente.route("/comprar/<int:membresia_id>", methods=["POST"])
@solo_cliente
def comprar(membresia_id):
    try:
        from datetime import date, timedelta
        conn = get_connection(); cur = conn.cursor()

        # Obtener datos de la membresia
        cur.execute("SELECT precio, duracion_dias FROM Membresias WHERE membresia_id=?", membresia_id)
        mem = cur.fetchone()

        fecha_inicio = date.today()
        fecha_fin    = fecha_inicio + timedelta(days=mem[1])

        # Buscar el primer empleado admin para asignar
        cur.execute("SELECT TOP 1 empleado_id FROM Empleados")
        empleado = cur.fetchone()

        cur.execute("""
            INSERT INTO Inscripciones
                (usuario_id, membresia_id, empleado_id,
                 fecha_inicio, fecha_fin, estado, total_pagado)
            VALUES (?,?,?,?,?,'Activa',?)
        """, session["usuario_id"], membresia_id,
            empleado[0], fecha_inicio, fecha_fin, mem[0])

        conn.commit(); conn.close()
    except:
        pass
    return redirect(url_for("cliente.perfil"))