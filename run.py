import sys
import os
import secrets
import time
from flask import Flask, render_template, request, redirect, url_for, session
from flask_mail import Mail, Message
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from app.database import get_connection

app = Flask(__name__, template_folder="app/templates", static_folder="static")
app.secret_key = "primegym2026"

app.config["MAIL_SERVER"]  = "smtp.gmail.com"
app.config["MAIL_PORT"]    = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USERNAME"] = "john.sena2310@gmail.com"
app.config["MAIL_PASSWORD"] = "vitk zvzj zvuo ikbl"

mail = Mail(app)

UPLOAD_FOLDER      = "static/images/perfiles"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# Inicio
@app.route("/")
def index():
    return render_template("index.html")

# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        email      = request.form["email"]
        contrasena = request.form["contrasena"]
        try:
            conn = get_connection(); cur = conn.cursor()
            cur.execute("SELECT usuario_id, nombre, rol, contrasena FROM Usuarios WHERE email=?", email)
            usuario = cur.fetchone()
            conn.close()
            if usuario and check_password_hash(usuario[3], contrasena):
                session["usuario_id"] = usuario[0]
                session["nombre"]     = usuario[1]
                session["rol"]        = usuario[2]
                if usuario[2] == "admin":
                    return redirect(url_for("admin_dashboard"))
                else:
                    return redirect(url_for("perfil"))
            else:
                error = "Email o contraseña incorrectos"
        except Exception as e:
            error = str(e)
    return render_template("login.html", error=error)

# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# Registro
@app.route("/registro", methods=["GET", "POST"])
def registro():
    error = None
    if request.method == "POST":
        nombre     = request.form["nombre"]
        email      = request.form["email"]
        contrasena = generate_password_hash(request.form["contrasena"])
        telefono   = request.form.get("telefono", "")
        cedula     = request.form.get("cedula", "")
        try:
            conn = get_connection(); cur = conn.cursor()
            cur.execute("""
                INSERT INTO Usuarios (nombre, email, contrasena, rol, telefono, cedula)
                VALUES (?,?,?,'cliente',?,?)
            """, nombre, email, contrasena, telefono, cedula)
            cur.execute("""
                INSERT INTO Clientes (nombre, email, telefono, cedula)
                VALUES (?,?,?,?)
            """, nombre, email, telefono, cedula)
            conn.commit()
            conn.close()
            try:
                msg = Message(
                    subject="Bienvenido a PRIME Gym",
                    sender="john.sena2310@gmail.com",
                    recipients=[email]
                )
                msg.html = f"""
                <div style="font-family:Arial;max-width:500px;margin:auto;background:#0a0a0a;padding:30px;border-radius:12px;color:white;border:1px solid #c9a84c;">
                    <div style="text-align:center;margin-bottom:20px;">
                        <h1 style="color:#c9a84c;font-size:28px;margin:0;">PRIME GYM</h1>
                        <p style="color:#a8a8b3;margin:5px 0;">Bienvenido a la familia</p>
                    </div>
                    <p style="color:#eaeaea;">Hola <strong>{nombre}</strong>,</p>
                    <p style="color:#a8a8b3;">Tu cuenta ha sido creada exitosamente.</p>
                    <a href="http://localhost:5000/cliente/membresias"
                       style="display:block;background:linear-gradient(135deg,#c9a84c,#e8c96a);color:#0a0a0a;padding:14px;border-radius:8px;text-align:center;text-decoration:none;font-weight:900;margin:20px 0;">
                       Ver Planes Disponibles
                    </a>
                    <p style="color:#a8a8b3;font-size:12px;text-align:center;">Gracias por unirte a PRIME Gym 💪</p>
                </div>
                """
                mail.send(msg)
            except Exception as e:
                print("ERROR EMAIL BIENVENIDA:", e)
            return redirect(url_for("login"))
        except Exception as e:
            if "UNIQUE" in str(e) or "duplicate" in str(e).lower():
                error = "Ese email ya esta registrado"
            else:
                error = str(e)
    return render_template("registro.html", error=error)

# Olvide contrasena
@app.route("/olvide-contrasena", methods=["GET", "POST"])
def olvide_contrasena():
    mensaje = None
    error   = None
    if request.method == "POST":
        email = request.form["email"]
        try:
            conn = get_connection(); cur = conn.cursor()
            cur.execute("SELECT usuario_id FROM Usuarios WHERE email=?", email)
            usuario = cur.fetchone()
            if usuario:
                token = secrets.token_urlsafe(32)
                cur.execute("UPDATE Usuarios SET reset_token=? WHERE email=?", token, email)
                conn.commit()
                link = f"http://localhost:5000/reset/{token}"
                msg  = Message(
                    subject="Recupera tu contraseña - PRIME Gym",
                    sender="john.sena2310@gmail.com",
                    recipients=[email]
                )
                msg.html = f"""
                <div style="font-family:Arial;max-width:500px;margin:auto;background:#16213e;padding:30px;border-radius:12px;color:white;">
                    <h2 style="color:#c9a84c;">PRIME GYM</h2>
                    <p>Recibimos una solicitud para restablecer tu contraseña.</p>
                    <a href="{link}" style="display:block;background:#c9a84c;color:#0a0a0a;padding:14px;border-radius:8px;text-align:center;text-decoration:none;font-weight:bold;margin:20px 0;">
                       Restablecer Contraseña
                    </a>
                    <p style="color:#a8a8b3;font-size:12px;">Si no solicitaste esto, ignora este email.</p>
                </div>
                """
                mail.send(msg)
                mensaje = "Te enviamos un email con las instrucciones"
            else:
                error = "No existe una cuenta con ese email"
            conn.close()
        except Exception as e:
            error = str(e)
    return render_template("olvide_contrasena.html", mensaje=mensaje, error=error)

# Reset contrasena
@app.route("/reset/<token>", methods=["GET", "POST"])
def reset_contrasena(token):
    error = None
    if request.method == "POST":
        nueva = request.form["contrasena"]
        try:
            conn = get_connection(); cur = conn.cursor()
            cur.execute("SELECT usuario_id FROM Usuarios WHERE reset_token=?", token)
            usuario = cur.fetchone()
            if usuario:
                cur.execute("""
                    UPDATE Usuarios SET contrasena=?, reset_token=NULL
                    WHERE reset_token=?
                """, generate_password_hash(nueva), token)
                conn.commit(); conn.close()
                return redirect(url_for("login"))
            else:
                error = "El link no es valido o ya expiro"
            conn.close()
        except Exception as e:
            error = str(e)
    return render_template("reset_contrasena.html", token=token, error=error)

# Cambiar contrasena
@app.route("/cambiar-contrasena", methods=["GET", "POST"])
def cambiar_contrasena():
    if "usuario_id" not in session:
        return redirect(url_for("login"))
    error   = None
    mensaje = None
    if request.method == "POST":
        actual    = request.form["contrasena_actual"]
        nueva     = request.form["contrasena_nueva"]
        confirmar = request.form["confirmar"]
        if nueva != confirmar:
            error = "Las contraseñas nuevas no coinciden"
        else:
            try:
                conn = get_connection(); cur = conn.cursor()
                cur.execute("SELECT contrasena FROM Usuarios WHERE usuario_id=?", session["usuario_id"])
                usuario = cur.fetchone()
                if check_password_hash(usuario[0], actual):
                    cur.execute("UPDATE Usuarios SET contrasena=? WHERE usuario_id=?",
                                generate_password_hash(nueva), session["usuario_id"])
                    conn.commit(); conn.close()
                    mensaje = "Contraseña actualizada correctamente"
                else:
                    error = "La contraseña actual es incorrecta"
                    conn.close()
            except Exception as e:
                error = str(e)
    return render_template("cambiar_contrasena.html", error=error, mensaje=mensaje)

# Perfil cliente
@app.route("/cliente/perfil")
def perfil():
    if "usuario_id" not in session:
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT usuario_id, nombre, email, telefono, cedula, ciudad,
                   CAST(fecha_nac AS VARCHAR(10)), foto_perfil
            FROM Usuarios WHERE usuario_id=?
        """, session["usuario_id"])
        usuario = cur.fetchone()
        cur.execute("""
            SELECT m.nombre, m.descripcion,
                   CAST(i.fecha_inicio AS VARCHAR(10)),
                   CAST(i.fecha_fin AS VARCHAR(10)),
                   i.estado, i.total_pagado, i.inscripcion_id
            FROM Inscripciones i
            JOIN Membresias m ON m.membresia_id = i.membresia_id
            WHERE i.usuario_id=? AND i.estado='Activa'
        """, session["usuario_id"])
        membresia = cur.fetchone()
        cur.execute("SELECT membresia_id, nombre, duracion_dias, precio FROM Membresias ORDER BY precio")
        planes = cur.fetchall()
        conn.close()
    except Exception as e:
        print(e)
        usuario = None; membresia = None; planes = []
    return render_template("cliente/perfil.html", usuario=usuario, membresia=membresia, planes=planes)

# Editar perfil
@app.route("/cliente/editar-perfil", methods=["GET", "POST"])
def editar_perfil():
    if "usuario_id" not in session:
        return redirect(url_for("login"))
    error = None; mensaje = None
    if request.method == "POST":
        try:
            conn = get_connection(); cur = conn.cursor()
            cur.execute("""
                UPDATE Usuarios SET nombre=?, telefono=?, ciudad=?, cedula=?, fecha_nac=?
                WHERE usuario_id=?
            """, request.form["nombre"], request.form["telefono"],
                request.form["ciudad"], request.form["cedula"],
                request.form["fecha_nac"] or None, session["usuario_id"])
            conn.commit(); conn.close()
            session["nombre"] = request.form["nombre"]
            mensaje = "Perfil actualizado correctamente"
        except Exception as e:
            error = str(e)
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT nombre, email, telefono, ciudad, cedula, CAST(fecha_nac AS VARCHAR(10))
            FROM Usuarios WHERE usuario_id=?
        """, session["usuario_id"])
        usuario = cur.fetchone()
        conn.close()
    except:
        usuario = None
    return render_template("cliente/editar_perfil.html", usuario=usuario, error=error, mensaje=mensaje)

# Subir foto
@app.route("/cliente/subir-foto", methods=["POST"])
def subir_foto():
    if "usuario_id" not in session:
        return redirect(url_for("login"))
    if "foto" not in request.files:
        return redirect(url_for("perfil"))
    foto = request.files["foto"]
    if foto and allowed_file(foto.filename):
        extension  = foto.filename.rsplit(".", 1)[1].lower()
        nombre_foto = f"user_{session['usuario_id']}_{int(time.time())}.{extension}"
        foto.save(os.path.join(UPLOAD_FOLDER, nombre_foto))
        try:
            conn = get_connection(); cur = conn.cursor()
            cur.execute("UPDATE Usuarios SET foto_perfil=? WHERE usuario_id=?",
                        nombre_foto, session["usuario_id"])
            conn.commit(); conn.close()
        except Exception as e:
            print(e)
    return redirect(url_for("perfil"))

# Entrenadores
@app.route("/cliente/entrenadores")
def entrenadores():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT empleado_id, nombre, especialidad, experiencia_anos,
                   descripcion, foto_perfil, video_youtube
            FROM Empleados WHERE cargo='Entrenador' AND activo=1 ORDER BY nombre
        """)
        entrenadores = cur.fetchall()
        cur.execute("""
            SELECT c.empleado_id, u.nombre, c.comentario, c.calificacion,
                   CAST(c.fecha AS VARCHAR(10))
            FROM Comentarios c
            JOIN Usuarios u ON u.usuario_id = c.usuario_id
            ORDER BY c.fecha DESC
        """)
        comentarios = cur.fetchall()
        conn.close()
    except:
        entrenadores = []; comentarios = []
    return render_template("cliente/entrenadores.html", entrenadores=entrenadores, comentarios=comentarios)

# Comentar
@app.route("/cliente/comentar/<int:empleado_id>", methods=["POST"])
def comentar(empleado_id):
    if "usuario_id" not in session:
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            INSERT INTO Comentarios (empleado_id, usuario_id, comentario, calificacion)
            VALUES (?,?,?,?)
        """, empleado_id, session["usuario_id"],
            request.form["comentario"], int(request.form["calificacion"]))
        conn.commit(); conn.close()
    except:
        pass
    return redirect(url_for("entrenadores"))

# Clases
@app.route("/cliente/clases")
def clases():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT cl.clase_id, cl.nombre, e.nombre, cl.horario,
                   cl.capacidad_max, CAST(cl.fecha AS VARCHAR(10)),
                   cl.descripcion, cl.precio, cl.dia, cl.hora,
                   e.foto_perfil, e.especialidad
            FROM Clases cl
            JOIN Empleados e ON e.empleado_id = cl.empleado_id
            ORDER BY cl.dia, cl.hora
        """)
        clases = cur.fetchall()
        inscritas = []
        if "usuario_id" in session:
            cur.execute("SELECT clase_id FROM InscripcionesClases WHERE usuario_id=?",
                        session["usuario_id"])
            inscritas = [row[0] for row in cur.fetchall()]
        conn.close()
    except Exception as e:
        print(e)
        clases = []; inscritas = []
    return render_template("cliente/clases.html", clases=clases, inscritas=inscritas)

# Mis clases
@app.route("/cliente/mis-clases")
def mis_clases():
    if "usuario_id" not in session:
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT cl.nombre, e.nombre, cl.horario, cl.dia,
                   cl.hora, cl.descripcion,
                   CAST(ic.fecha_inscripcion AS VARCHAR(20))
            FROM InscripcionesClases ic
            JOIN Clases    cl ON cl.clase_id    = ic.clase_id
            JOIN Empleados e  ON e.empleado_id  = cl.empleado_id
            WHERE ic.usuario_id=?
            ORDER BY cl.dia, cl.hora
        """, session["usuario_id"])
        mis_clases = cur.fetchall()
        conn.close()
    except Exception as e:
        print(e)
        mis_clases = []
    return render_template("cliente/mis_clases.html", mis_clases=mis_clases)

# Inscribirse a una clase
@app.route("/cliente/inscribir-clase/<int:clase_id>", methods=["POST"])
def inscribir_clase(clase_id):
    if "usuario_id" not in session:
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("SELECT id FROM InscripcionesClases WHERE usuario_id=? AND clase_id=?",
                    session["usuario_id"], clase_id)
        if cur.fetchone():
            conn.close()
            return redirect(url_for("clases"))
        cur.execute("INSERT INTO InscripcionesClases (usuario_id, clase_id) VALUES (?,?)",
                    session["usuario_id"], clase_id)
        conn.commit(); conn.close()
    except Exception as e:
        print("ERROR INSCRIBIR CLASE:", e)
    return redirect(url_for("clases"))

# Cancelar inscripcion a clase
@app.route("/cliente/cancelar-clase/<int:clase_id>", methods=["POST"])
def cancelar_clase(clase_id):
    if "usuario_id" not in session:
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("DELETE FROM InscripcionesClases WHERE usuario_id=? AND clase_id=?",
                    session["usuario_id"], clase_id)
        conn.commit(); conn.close()
    except Exception as e:
        print("ERROR CANCELAR CLASE:", e)
    return redirect(url_for("clases"))

# Sedes
@app.route("/cliente/sedes")
def sedes():
    sedes = [
        {"nombre": "PRIME Gym - El Poblado", "direccion": "Calle 10 #43E-31, El Poblado",
         "telefono": "604 311 2233", "horario": "Lunes a Viernes 5am-10pm | Sabados 6am-8pm",
         "mapa": "https://maps.google.com/?q=El+Poblado+Medellin"},
        {"nombre": "PRIME Gym - Laureles", "direccion": "Circular 73 #39-15, Laureles",
         "telefono": "604 322 4455", "horario": "Lunes a Viernes 5am-10pm | Sabados 6am-8pm",
         "mapa": "https://maps.google.com/?q=Laureles+Medellin"},
        {"nombre": "PRIME Gym - Bello", "direccion": "Calle 50 #48-20, Centro, Bello",
         "telefono": "604 333 6677", "horario": "Lunes a Viernes 5am-10pm | Sabados 6am-8pm",
         "mapa": "https://maps.google.com/?q=Bello+Antioquia"},
    ]
    return render_template("cliente/sedes.html", sedes=sedes)

# Membresias cliente
@app.route("/cliente/membresias")
def membresias_cliente():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("SELECT membresia_id, nombre, duracion_dias, precio, descripcion FROM Membresias ORDER BY precio")
        membresias = cur.fetchall()
        conn.close()
    except:
        membresias = []
    return render_template("cliente/membresias.html", membresias=membresias)

# Comprar membresia
@app.route("/cliente/comprar/<int:membresia_id>", methods=["POST"])
def comprar(membresia_id):
    if "usuario_id" not in session:
        return redirect(url_for("login"))
    try:
        from datetime import date, timedelta
        conn = get_connection(); cur = conn.cursor()
        cur.execute("SELECT precio, duracion_dias, nombre FROM Membresias WHERE membresia_id=?", membresia_id)
        mem = cur.fetchone()
        fecha_inicio = date.today()
        fecha_fin    = fecha_inicio + timedelta(days=mem[1])
        cur.execute("SELECT TOP 1 empleado_id FROM Empleados")
        empleado = cur.fetchone()
        cur.execute("""
            INSERT INTO Inscripciones
                (cliente_id, usuario_id, membresia_id, empleado_id,
                 fecha_inicio, fecha_fin, estado, total_pagado)
            VALUES (?,?,?,?,?,?,'Activa',?)
        """, session["usuario_id"], session["usuario_id"],
            membresia_id, empleado[0], fecha_inicio, fecha_fin, mem[0])
        conn.commit()
        cur.execute("SELECT email, nombre FROM Usuarios WHERE usuario_id=?", session["usuario_id"])
        cliente = cur.fetchone()
        conn.close()
        try:
            msg = Message(subject="Membresía confirmada - PRIME Gym",
                          sender="john.sena2310@gmail.com", recipients=[cliente[0]])
            msg.html = f"""
            <div style="font-family:Arial;max-width:500px;margin:auto;background:#0a0a0a;padding:30px;border-radius:12px;color:white;border:1px solid #c9a84c;">
                <h1 style="color:#c9a84c;text-align:center;">PRIME GYM</h1>
                <p>Hola <strong>{cliente[1]}</strong>, tu membresía fue activada.</p>
                <div style="background:#16213e;border-radius:8px;padding:20px;margin:20px 0;">
                    <p>Plan: <strong>{mem[2]}</strong></p>
                    <p>Inicio: {fecha_inicio} | Fin: {fecha_fin}</p>
                    <p style="color:#c9a84c;">Total: ${mem[0]:,.0f}</p>
                </div>
                <a href="http://localhost:5000/cliente/perfil"
                   style="display:block;background:#c9a84c;color:#0a0a0a;padding:14px;border-radius:8px;text-align:center;text-decoration:none;font-weight:bold;">
                   Ver mi perfil
                </a>
            </div>
            """
            mail.send(msg)
        except Exception as e:
            print("ERROR EMAIL:", e)
    except Exception as e:
        print("ERROR COMPRAR:", e)
    return redirect(url_for("perfil"))

# Cancelar membresia
@app.route("/cliente/cancelar-membresia/<int:inscripcion_id>", methods=["POST"])
def cancelar_membresia(inscripcion_id):
    if "usuario_id" not in session:
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("UPDATE Inscripciones SET estado='Cancelada' WHERE inscripcion_id=? AND usuario_id=?",
                    inscripcion_id, session["usuario_id"])
        conn.commit(); conn.close()
    except Exception as e:
        print("ERROR CANCELAR:", e)
    return redirect(url_for("perfil"))

# Cambiar membresia
@app.route("/cliente/cambiar-membresia/<int:inscripcion_id>/<int:membresia_id>", methods=["POST"])
def cambiar_membresia(inscripcion_id, membresia_id):
    if "usuario_id" not in session:
        return redirect(url_for("login"))
    try:
        from datetime import date, timedelta
        conn = get_connection(); cur = conn.cursor()
        cur.execute("UPDATE Inscripciones SET estado='Cancelada' WHERE inscripcion_id=? AND usuario_id=?",
                    inscripcion_id, session["usuario_id"])
        cur.execute("SELECT precio, duracion_dias FROM Membresias WHERE membresia_id=?", membresia_id)
        mem = cur.fetchone()
        fecha_inicio = date.today()
        fecha_fin    = fecha_inicio + timedelta(days=mem[1])
        cur.execute("SELECT TOP 1 empleado_id FROM Empleados")
        empleado = cur.fetchone()
        cur.execute("""
            INSERT INTO Inscripciones
                (cliente_id, usuario_id, membresia_id, empleado_id,
                 fecha_inicio, fecha_fin, estado, total_pagado)
            VALUES (?,?,?,?,?,?,'Activa',?)
        """, session["usuario_id"], session["usuario_id"],
            membresia_id, empleado[0], fecha_inicio, fecha_fin, mem[0])
        conn.commit(); conn.close()
    except Exception as e:
        print("ERROR CAMBIAR:", e)
    return redirect(url_for("perfil"))

# Historial de membresias
@app.route("/cliente/historial")
def historial():
    if "usuario_id" not in session:
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT m.nombre, m.descripcion,
                   CAST(i.fecha_inicio AS VARCHAR(10)),
                   CAST(i.fecha_fin AS VARCHAR(10)),
                   i.estado, i.total_pagado
            FROM Inscripciones i
            JOIN Membresias m ON m.membresia_id = i.membresia_id
            WHERE i.usuario_id=?
            ORDER BY i.fecha_inicio DESC
        """, session["usuario_id"])
        historial = cur.fetchall()
        conn.close()
    except Exception as e:
        print(e)
        historial = []
    return render_template("cliente/historial.html", historial=historial)

# Mi resena
@app.route("/cliente/mi-resena", methods=["GET", "POST"])
def mi_resena():
    if "usuario_id" not in session:
        return redirect(url_for("login"))
    mensaje = None
    error   = None
    if request.method == "POST":
        try:
            foto_antes_nombre   = None
            foto_despues_nombre = None
            if "foto_antes" in request.files:
                foto = request.files["foto_antes"]
                if foto and allowed_file(foto.filename):
                    ext = foto.filename.rsplit(".", 1)[1].lower()
                    foto_antes_nombre = f"antes_{session['usuario_id']}_{int(time.time())}.{ext}"
                    foto.save(os.path.join("static/images/perfiles", foto_antes_nombre))
            if "foto_despues" in request.files:
                foto = request.files["foto_despues"]
                if foto and allowed_file(foto.filename):
                    ext = foto.filename.rsplit(".", 1)[1].lower()
                    foto_despues_nombre = f"despues_{session['usuario_id']}_{int(time.time())}.{ext}"
                    foto.save(os.path.join("static/images/perfiles", foto_despues_nombre))
            conn = get_connection(); cur = conn.cursor()
            cur.execute("""
                INSERT INTO Resenas
                    (nombre, texto, foto, video_youtube,
                     usuario_id, foto_antes, foto_despues)
                VALUES (?,?,?,?,?,?,?)
            """, session["nombre"], request.form["texto"], None,
                request.form.get("video_youtube", ""),
                session["usuario_id"], foto_antes_nombre, foto_despues_nombre)
            conn.commit(); conn.close()
            mensaje = "Tu reseña fue enviada correctamente"
        except Exception as e:
            error = str(e)
    return render_template("cliente/mi_resena.html", mensaje=mensaje, error=error)

# Resenas publicas
@app.route("/resenas")
def resenas():
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT resena_id, nombre, texto, foto, video_youtube, foto_antes, foto_despues
            FROM Resenas WHERE activa=1
            ORDER BY fecha DESC
        """)
        resenas = cur.fetchall()
        conn.close()
    except Exception as e:
        print(e)
        resenas = []
    return render_template("resenas.html", resenas=resenas)

# Admin dashboard
@app.route("/admin/")
def admin_dashboard():
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM Usuarios WHERE rol='cliente'")
        total_clientes = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM Empleados")
        total_empleados = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM Inscripciones WHERE estado='Activa'")
        total_inscripciones = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM Clases")
        total_clases = cur.fetchone()[0]
        conn.close()
    except:
        total_clientes = total_empleados = total_inscripciones = total_clases = 0
    return render_template("admin/dashboard.html",
        total_clientes=total_clientes, total_empleados=total_empleados,
        total_inscripciones=total_inscripciones, total_clases=total_clases)

# Admin clientes
@app.route("/admin/clientes")
def admin_clientes():
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT usuario_id, cedula, nombre, email, telefono, ciudad FROM Usuarios WHERE rol='cliente' ORDER BY nombre")
    clientes = cur.fetchall()
    conn.close()
    return render_template("admin/clientes.html", clientes=clientes)

# Admin empleados
@app.route("/admin/empleados")
def admin_empleados():
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    conn = get_connection(); cur = conn.cursor()
    cur.execute("""
        SELECT empleado_id, cedula, nombre, cargo, especialidad, salario,
               telefono, experiencia_anos, video_youtube, foto_perfil, sede
        FROM Empleados ORDER BY nombre
    """)
    empleados = cur.fetchall()
    conn.close()
    return render_template("admin/empleados.html", empleados=empleados)

# Admin agregar empleado
@app.route("/admin/empleados/agregar", methods=["POST"])
def admin_agregar_empleado():
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            INSERT INTO Empleados (cedula, nombre, cargo, especialidad, salario, telefono,
                                   experiencia_anos, descripcion, video_youtube, sede)
            VALUES (?,?,?,?,?,?,?,?,?,?)
        """, request.form["cedula"], request.form["nombre"],
            request.form["cargo"], request.form["especialidad"],
            float(request.form["salario"]), request.form["telefono"],
            int(request.form.get("experiencia_anos") or 0),
            request.form.get("descripcion", ""),
            request.form.get("video_youtube", ""),
            request.form.get("sede", ""))
        conn.commit(); conn.close()
    except Exception as e:
        print(e)
    return redirect(url_for("admin_empleados"))

# Admin editar empleado -- Crear Empleado
@app.route("/admin/empleados/editar/<int:id>", methods=["GET", "POST"])
def admin_editar_empleado(id):
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    mensaje = None
    error   = None
    if request.method == "POST":
        try:
            conn = get_connection(); cur = conn.cursor()
            cur.execute("""
                UPDATE Empleados
                SET cedula=?, nombre=?, cargo=?, especialidad=?,
                    salario=?, telefono=?, experiencia_anos=?,
                    descripcion=?, video_youtube=?, sede=?
                WHERE empleado_id=?
            """, request.form["cedula"], request.form["nombre"],
                request.form["cargo"], request.form["especialidad"],
                float(request.form["salario"]), request.form["telefono"],
                int(request.form.get("experiencia_anos") or 0),
                request.form.get("descripcion", ""),
                request.form.get("video_youtube", ""),
                request.form.get("sede", ""), id)
            conn.commit(); conn.close()
            mensaje = "Empleado actualizado correctamente"
        except Exception as e:
            error = str(e)
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT empleado_id, cedula, nombre, cargo, especialidad,
                   salario, telefono, experiencia_anos, video_youtube,
                   foto_perfil, sede
            FROM Empleados WHERE empleado_id=?
        """, id)
        empleado = cur.fetchone()
        conn.close()
    except:
        empleado = None
    return render_template("admin/editar_empleado.html",
        empleado=empleado, mensaje=mensaje, error=error)

# Admin eliminar empleado
@app.route("/admin/empleados/eliminar/<int:id>")
def admin_eliminar_empleado(id):
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("DELETE FROM Comentarios WHERE empleado_id=?", id)
        cur.execute("DELETE FROM Clases WHERE empleado_id=?", id)
        cur.execute("UPDATE Inscripciones SET empleado_id=NULL WHERE empleado_id=?", id)
        cur.execute("DELETE FROM Empleados WHERE empleado_id=?", id)
        conn.commit(); conn.close()
    except Exception as e:
        print("ERROR ELIMINAR EMPLEADO:", e)
    return redirect(url_for("admin_empleados"))

# Admin subir foto entrenador
@app.route("/admin/empleados/subir-foto/<int:empleado_id>", methods=["POST"])
def admin_subir_foto_empleado(empleado_id):
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    if "foto" not in request.files:
        return redirect(url_for("admin_empleados"))
    foto = request.files["foto"]
    if foto and allowed_file(foto.filename):
        extension   = foto.filename.rsplit(".", 1)[1].lower()
        nombre_foto = f"entrenador_{empleado_id}_{int(time.time())}.{extension}"
        foto.save(os.path.join(UPLOAD_FOLDER, nombre_foto))
        try:
            conn = get_connection(); cur = conn.cursor()
            cur.execute("UPDATE Empleados SET foto_perfil=? WHERE empleado_id=?",
                        nombre_foto, empleado_id)
            conn.commit(); conn.close()
        except Exception as e:
            print(e)
    return redirect(url_for("admin_empleados"))

# Admin clases
@app.route("/admin/clases")
def admin_clases():
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT empleado_id, nombre FROM Empleados WHERE cargo='Entrenador' ORDER BY nombre")
    entrenadores = cur.fetchall()
    print("ENTRENADORES:", entrenadores)
    cur.execute("""
        SELECT cl.clase_id, cl.nombre, e.nombre, cl.horario,
               cl.capacidad_max, cl.dia, cl.hora, cl.descripcion, cl.precio
        FROM Clases cl
        JOIN Empleados e ON e.empleado_id = cl.empleado_id
        ORDER BY cl.dia, cl.hora
    """)
    clases = cur.fetchall()
    print("CLASES:", clases)
    conn.close()
    return render_template("admin/clases.html", clases=clases, entrenadores=entrenadores)

# Admin agregar clase
@app.route("/admin/clases/agregar", methods=["POST"])
def admin_agregar_clase():
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            INSERT INTO Clases
                (nombre, empleado_id, horario, capacidad_max,
                 fecha, descripcion, precio, dia, hora)
            VALUES (?,?,?,?,GETDATE(),?,?,?,?)
        """, request.form["nombre"],
            int(request.form["empleado_id"]),
            request.form["horario"],
            int(request.form["capacidad_max"]),
            request.form.get("descripcion", ""),
            float(request.form.get("precio") or 0),
            request.form.get("dia", ""),
            request.form.get("hora", ""))
        conn.commit(); conn.close()
    except Exception as e:
        print("ERROR AGREGAR CLASE:", e)
    return redirect(url_for("admin_clases"))

# Admin eliminar clase
@app.route("/admin/clases/eliminar/<int:id>")
def admin_eliminar_clase(id):
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("DELETE FROM InscripcionesClases WHERE clase_id=?", id)
        cur.execute("DELETE FROM Clases WHERE clase_id=?", id)
        conn.commit(); conn.close()
    except Exception as e:
        print(e)
    return redirect(url_for("admin_clases"))

# Admin membresias
@app.route("/admin/membresias")
def admin_membresias():
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT membresia_id, nombre, duracion_dias, precio, descripcion FROM Membresias ORDER BY precio")
    membresias = cur.fetchall()
    conn.close()
    return render_template("admin/membresias.html", membresias=membresias)

# Admin agregar membresia
@app.route("/admin/membresias/agregar", methods=["POST"])
def admin_agregar_membresia():
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("INSERT INTO Membresias (nombre, duracion_dias, precio, descripcion) VALUES (?,?,?,?)",
                    request.form["nombre"], int(request.form["duracion_dias"]),
                    float(request.form["precio"]), request.form["descripcion"])
        conn.commit(); conn.close()
    except:
        pass
    return redirect(url_for("admin_membresias"))

# Admin eliminar membresia
@app.route("/admin/membresias/eliminar/<int:id>")
def admin_eliminar_membresia(id):
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("DELETE FROM Membresias WHERE membresia_id=?", id)
        conn.commit(); conn.close()
    except:
        pass
    return redirect(url_for("admin_membresias"))

# Admin inscripciones
@app.route("/admin/inscripciones")
def admin_inscripciones():
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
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

# Admin cancelar inscripcion
@app.route("/admin/inscripciones/cancelar/<int:id>")
def admin_cancelar_inscripcion(id):
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("UPDATE Inscripciones SET estado='Cancelada' WHERE inscripcion_id=?", id)
        conn.commit(); conn.close()
    except:
        pass
    return redirect(url_for("admin_inscripciones"))

# Admin comentarios
@app.route("/admin/comentarios")
def admin_comentarios():
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    conn = get_connection(); cur = conn.cursor()
    cur.execute("""
        SELECT c.comentario_id, e.nombre, u.nombre, c.comentario, c.calificacion,
               CAST(c.fecha AS VARCHAR(20))
        FROM Comentarios c
        JOIN Empleados e ON e.empleado_id = c.empleado_id
        JOIN Usuarios  u ON u.usuario_id  = c.usuario_id
        ORDER BY c.fecha DESC
    """)
    comentarios = cur.fetchall()
    conn.close()
    return render_template("admin/comentarios.html", comentarios=comentarios)

# Admin eliminar comentario
@app.route("/admin/comentarios/eliminar/<int:id>")
def admin_eliminar_comentario(id):
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("DELETE FROM Comentarios WHERE comentario_id=?", id)
        conn.commit(); conn.close()
    except:
        pass
    return redirect(url_for("admin_comentarios"))

# Admin resenas
@app.route("/admin/resenas")
def admin_resenas():
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("SELECT resena_id, nombre, texto, foto, video_youtube, activa FROM Resenas ORDER BY fecha DESC")
        resenas = cur.fetchall()
        conn.close()
    except:
        resenas = []
    return render_template("admin/resenas.html", resenas=resenas)

# Admin agregar resena
@app.route("/admin/resenas/agregar", methods=["POST"])
def admin_agregar_resena():
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    try:
        foto_nombre = None
        if "foto" in request.files:
            foto = request.files["foto"]
            if foto and allowed_file(foto.filename):
                extension   = foto.filename.rsplit(".", 1)[1].lower()
                foto_nombre = f"resena_{int(time.time())}.{extension}"
                foto.save(os.path.join("static/images/perfiles", foto_nombre))
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            INSERT INTO Resenas (nombre, texto, foto, video_youtube)
            VALUES (?,?,?,?)
        """, request.form["nombre"], request.form["texto"],
            foto_nombre, request.form.get("video_youtube", ""))
        conn.commit(); conn.close()
    except Exception as e:
        print(e)
    return redirect(url_for("admin_resenas"))

# Admin eliminar resena
@app.route("/admin/resenas/eliminar/<int:id>")
def admin_eliminar_resena(id):
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("DELETE FROM Resenas WHERE resena_id=?", id)
        conn.commit(); conn.close()
    except:
        pass
    return redirect(url_for("admin_resenas"))

# Admin crear admin
@app.route("/admin/crear-admin", methods=["GET", "POST"])
def admin_crear_admin():
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    error = None
    if request.method == "POST":
        try:
            conn = get_connection(); cur = conn.cursor()
            cur.execute("INSERT INTO Usuarios (nombre, email, contrasena, rol) VALUES (?,?,?,'admin')",
                        request.form["nombre"], request.form["email"],
                        generate_password_hash(request.form["contrasena"]))
            conn.commit(); conn.close()
            return redirect(url_for("admin_dashboard"))
        except Exception as e:
            error = "Ese email ya existe" if "UNIQUE" in str(e) else str(e)
    return render_template("admin/crear_admin.html", error=error)

# Admin asignar membresia
@app.route("/admin/asignar-membresia", methods=["GET", "POST"])
def admin_asignar_membresia():
    if "usuario_id" not in session or session["rol"] != "admin":
        return redirect(url_for("login"))
    mensaje = None
    error   = None
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("SELECT usuario_id, nombre, email FROM Usuarios WHERE rol='cliente' ORDER BY nombre")
        clientes = cur.fetchall()
        cur.execute("SELECT membresia_id, nombre, duracion_dias, precio FROM Membresias ORDER BY precio")
        membresias = cur.fetchall()
        conn.close()
    except:
        clientes = []; membresias = []
    if request.method == "POST":
        try:
            from datetime import date, timedelta
            conn = get_connection(); cur = conn.cursor()
            usuario_id   = int(request.form["usuario_id"])
            membresia_id = int(request.form["membresia_id"])
            fecha_inicio = date.fromisoformat(request.form["fecha_inicio"])
            cur.execute("SELECT precio, duracion_dias, nombre FROM Membresias WHERE membresia_id=?", membresia_id)
            mem = cur.fetchone()
            fecha_fin = fecha_inicio + timedelta(days=mem[1])
            cur.execute("SELECT TOP 1 empleado_id FROM Empleados")
            empleado = cur.fetchone()
            cur.execute("""
                INSERT INTO Inscripciones
                    (cliente_id, usuario_id, membresia_id, empleado_id,
                     fecha_inicio, fecha_fin, estado, total_pagado)
                VALUES (?,?,?,?,?,?,'Activa',?)
            """, usuario_id, usuario_id, membresia_id,
                empleado[0], fecha_inicio, fecha_fin, mem[0])
            conn.commit()
            cur.execute("SELECT email, nombre FROM Usuarios WHERE usuario_id=?", usuario_id)
            cliente = cur.fetchone()
            conn.close()
            try:
                msg = Message(
                    subject="Nueva membresía asignada - PRIME Gym",
                    sender="john.sena2310@gmail.com",
                    recipients=[cliente[0]]
                )
                msg.html = f"""
                <div style="font-family:Arial;max-width:500px;margin:auto;background:#0a0a0a;padding:30px;border-radius:12px;color:white;border:1px solid #c9a84c;">
                    <h1 style="color:#c9a84c;text-align:center;">PRIME GYM</h1>
                    <p>Hola <strong>{cliente[1]}</strong>,</p>
                    <p style="color:#a8a8b3;">El administrador te ha asignado una membresía.</p>
                    <div style="background:#16213e;border-radius:8px;padding:20px;margin:20px 0;">
                        <p>Plan: <strong>{mem[2]}</strong></p>
                        <p>Inicio: {fecha_inicio} | Fin: {fecha_fin}</p>
                        <p style="color:#c9a84c;">Total: ${mem[0]:,.0f}</p>
                    </div>
                    <a href="http://localhost:5000/cliente/perfil"
                       style="display:block;background:#c9a84c;color:#0a0a0a;padding:14px;border-radius:8px;text-align:center;text-decoration:none;font-weight:bold;">
                       Ver mi perfil
                    </a>
                </div>
                """
                mail.send(msg)
            except Exception as e:
                print("ERROR EMAIL:", e)
            mensaje = f"Membresía asignada correctamente a {cliente[1]}"
        except Exception as e:
            error = str(e)
    return render_template("admin/asignar_membresia.html",
        clientes=clientes, membresias=membresias,
        mensaje=mensaje, error=error)

if __name__ == "__main__":
    print("Arrancando servidor en http://localhost:5000")
    app.run(debug=True, port=5000)