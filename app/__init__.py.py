# Inicializa la aplicacion Flask
from flask import Flask

def create_app():
    app = Flask(__name__)
    app.secret_key = "primegym2026"  # Esta llave maneja las sesiones :p

    # Registra las rutas
    from app.auth.routes   import auth
    from app.admin.routes  import admin
    from app.cliente.routes import cliente

    app.register_blueprint(auth)
    app.register_blueprint(admin)
    app.register_blueprint(cliente)

    return app