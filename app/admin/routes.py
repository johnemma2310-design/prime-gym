# Rutas del ADMIN
from flask import Blueprint, render_template, request, redirect, url_for, session
from app.database import get_connection
from werkzeug.security import generate_password_hash
from functools import wraps

admin = Blueprint("admin", __name__, url_prefix="/admin")

#  Decorador: solo admins pueden entrar 
def solo_admin(f):
    @wraps(f)
    def decorador(*args, **kwargs):
        if "usuario_id" not in session or session["rol"] != "admin":
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorador

#  Dashboard principal del admin 
@admin.route("/")
@solo_admin
def dashboard():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM Clientes")
        total_clientes = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM Empleados")
        total_empleados = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM Inscripciones WHERE estado='Activa'")
        total_inscripciones = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM Clases")
        total_clases = cur.fetchone()[0]
        conn.close()
    except Exception as e:
        total_clientes = total_empleados = total_inscripciones = total_clases = 0

    return render_template("admin/dashboard.html",
        total_clientes=total_clientes,
        total_empleados=total_empleados,
        total_inscripciones=total_inscripciones,
        total_clases=total_clases
    )

#  Gestionar clientes 
@admin.route("/clientes")
@solo_admin
def clientes():
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT usuario_id, cedula, nombre, email, telefono, ciudad, activo FROM Usuarios WHERE rol='cliente' ORDER BY nombre")
    clientes = cur.fetchall()
    conn.close()
    return render_template("admin/clientes.html", clientes=clientes)

#  Gestionar empleados/entrenadores 
@admin.route("/empleados")
@solo_admin
def empleados():
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT empleado_id, cedula, nombre, cargo, especialidad, salario, telefono, experiencia_anos, video_youtube FROM Empleados ORDER BY nombre")
    empleados = cur.fetchall()
    conn.close()
    return render_template("admin/empleados.html", empleados=empleados)

#  Agregar empleado 
@admin.route("/empleados/agregar", methods=["POST"])
@solo_admin
def agregar_empleado():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            INSERT INTO Empleados
                (cedula, nombre, cargo, especialidad, salario, telefono,
                 experiencia_anos, descripcion, video_youtube)
            VALUES (?,?,?,?,?,?,?,?,?)
        """, request.form["cedula"], request.form["nombre"],
            request.form["cargo"], request.form["especialidad"],
            float(request.form["salario"]), request.form["telefono"],
            int(request.form["experiencia_anos"] or 0),
            request.form["descripcion"], request.form["video_youtube"])
        conn.commit(); conn.close()
    except Exception as e:
        pass
    return redirect(url_for("admin.empleados"))

#  Eliminar empleado
@admin.route("/empleados/eliminar/<int:id>")
@solo_admin
def eliminar_empleado(id):
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("DELETE FROM Empleados WHERE empleado_id=?", id)
        conn.commit(); conn.close()
    except:
        pass
    return redirect(url_for("admin.empleados"))

#  Gestionar membresias 
@admin.route("/membresias")
@solo_admin
def membresias():
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT membresia_id, nombre, duracion_dias, precio, descripcion FROM Membresias ORDER BY precio")
    membresias = cur.fetchall()
    conn.close()
    return render_template("admin/membresias.html", membresias=membresias)

#  Agregar membresia
@admin.route("/membresias/agregar", methods=["POST"])
@solo_admin
def agregar_membresia():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            INSERT INTO Membresias (nombre, duracion_dias, precio, descripcion)
            VALUES (?,?,?,?)
        """, request.form["nombre"], int(request.form["duracion_dias"]),
            float(request.form["precio"]), request.form["descripcion"])
        conn.commit(); conn.close()
    except:
        pass
    return redirect(url_for("admin.membresias"))

#  Eliminar membresia
@admin.route("/membresias/eliminar/<int:id>")
@solo_admin
def eliminar_membresia(id):
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("DELETE FROM Membresias WHERE membresia_id=?", id)
        conn.commit(); conn.close()
    except:
        pass
    return redirect(url_for("admin.membresias"))

#  Gestionar inscripciones
@admin.route("/inscripciones")
@solo_admin
def inscripciones():
    conn = get_connection(); cur = conn.cursor()
    cur.execute("""
        SELECT i.inscripcion_id, u.nombre, m.nombre,
               CAST(i.fecha_inicio AS VARCHAR(10)),
               CAST(i.fecha_fin AS VARCHAR(10)),
               i.estado, i.total_pagado
        FROM Inscripciones i
        JOIN Usuarios   u ON u.usuario_id   = i.usuario_id
        JOIN Membresias m ON m.membresia_id = i.membresia_id
        ORDER BY i.inscripcion_id DESC
    """)
    inscripciones = cur.fetchall()
    conn.close()
    return render_template("admin/inscripciones.html", inscripciones=inscripciones)

#  Crear admin nuevo
@admin.route("/crear-admin", methods=["GET", "POST"])
@solo_admin
def crear_admin():
    error = None
    if request.method == "POST":
        try:
            conn = get_connection(); cur = conn.cursor()
            cur.execute("""
                INSERT INTO Usuarios (nombre, email, contrasena, rol)
                VALUES (?,?,?,'admin')
            """, request.form["nombre"], request.form["email"],
                generate_password_hash(request.form["contrasena"]))
            conn.commit(); conn.close()
            return redirect(url_for("admin.dashboard"))
        except Exception as e:
            if "UNIQUE" in str(e):
                error = "Ese email ya existe"
            else:
                error = str(e)
    return render_template("admin/crear_admin.html", error=error)

#  Ver comentarios de entrenadores
@admin.route("/comentarios")
@solo_admin
def comentarios():
    conn = get_connection(); cur = conn.cursor()
    cur.execute("""
        SELECT c.comentario_id, e.nombre, u.nombre,
               c.comentario, c.calificacion,
               CAST(c.fecha AS VARCHAR(20))
        FROM Comentarios c
        JOIN Empleados e ON e.empleado_id = c.empleado_id
        JOIN Usuarios  u ON u.usuario_id  = c.usuario_id
        ORDER BY c.fecha DESC
    """)
    comentarios = cur.fetchall()
    conn.close()
    return render_template("admin/comentarios.html", comentarios=comentarios)

#  Eliminar comentario
@admin.route("/comentarios/eliminar/<int:id>")
@solo_admin
def eliminar_comentario(id):
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("DELETE FROM Comentarios WHERE comentario_id=?", id)
        conn.commit(); conn.close()
    except:
        pass
    return redirect(url_for("admin.comentarios"))