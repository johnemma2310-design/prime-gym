#  Rutas de autenticacion (login, logout, registro)
from flask import Blueprint, render_template, request, redirect, url_for, session
from app.database import get_connection
from werkzeug.security import generate_password_hash, check_password_hash

# Crear el blueprint de auth
auth = Blueprint("auth", __name__)

@auth.route("/")
def index():
    return render_template("index.html")

#  Pagina de login
@auth.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        email      = request.form["email"]
        contrasena = request.form["contrasena"]
        try:
            conn = get_connection()
            cur  = conn.cursor()
            cur.execute("SELECT usuario_id, nombre, rol, contrasena FROM Usuarios WHERE email=?", email)
            usuario = cur.fetchone()
            conn.close()

            if usuario and check_password_hash(usuario[3], contrasena):
                # Guardar datos del usuario en la sesion
                session["usuario_id"] = usuario[0]
                session["nombre"]     = usuario[1]
                session["rol"]        = usuario[2]

                # Redirigir segun el rol
                if usuario[2] == "admin":
                    return redirect(url_for("admin.dashboard"))
                else:
                    return redirect(url_for("cliente.perfil"))
            else:
                error = "Email o contrasena incorrectos"
        except Exception as e:
            error = str(e)

    return render_template("login.html", error=error)

#  Cerrar sesion 
@auth.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))

#  Registro de cliente nuevo
@auth.route("/registro", methods=["GET", "POST"])
def registro():
    error = None
    if request.method == "POST":
        nombre     = request.form["nombre"]
        email      = request.form["email"]
        contrasena = generate_password_hash(request.form["contrasena"])
        telefono   = request.form["telefono"]
        cedula     = request.form["cedula"]
        try:
            conn = get_connection()
            cur  = conn.cursor()
            cur.execute("""
                INSERT INTO Usuarios (nombre, email, contrasena, rol, telefono, cedula)
                VALUES (?,?,?,'cliente',?,?)
            """, nombre, email, contrasena, telefono, cedula)
            conn.commit()
            conn.close()
            return redirect(url_for("auth.login"))
        except Exception as e:
            if "UNIQUE" in str(e) or "duplicate" in str(e).lower():
                error = "Ese email ya esta registrado"
            else:
                error = str(e)

    return render_template("registro.html", error=error)