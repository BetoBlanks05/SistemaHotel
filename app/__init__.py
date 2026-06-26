from flask import Flask, render_template
from flask_cors import CORS

from app.controllers.habitacion_controller import habitacion_bp
from app.controllers.reserva_controller import reserva_bp
from app.controllers.factura_controller import factura_bp
from app.controllers.dashboard_controller import dashboard_bp 
from app.controllers.cliente_controller import cliente_bp
from app.controllers.auth_controller import auth_bp
from app.controllers.empresa_controller import empresa_bp
from app.controllers.tasks_controller import tasks_bp
from app.controllers.consumo_controller import consumo_bp

def create_app():
    # Instanciamos la aplicación
    app = Flask(__name__)
    
    # Habilitamos CORS para permitir peticiones desde el frontend
    CORS(app)

    # Registro de rutas de la API (Blueprints)
    app.register_blueprint(habitacion_bp)
    app.register_blueprint(reserva_bp)
    app.register_blueprint(factura_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(cliente_bp)
    app.register_blueprint(empresa_bp)
    app.register_blueprint(consumo_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(auth_bp)

    # Rutas para renderizar las vistas HTML
    @app.route('/login')
    def login_page():
        return render_template('login.html')

    @app.route('/cliente/login')
    def cliente_login_page():
        return render_template('cliente_login.html')

    @app.route('/cliente')
    def cliente_portal():
        return render_template('cliente.html')

    @app.route('/')
    def index():
        return render_template('index.html')

    return app

    