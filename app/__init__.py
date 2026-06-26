from flask import Flask, app, render_template
from flask_cors import CORS

from app.controllers.habitacion_controller import habitacion_bp
from app.controllers.reserva_controller import reserva_bp
from app.controllers.factura_controller import factura_bp
from app.controllers.dashboard_controller import dashboard_bp 
from app.controllers.cliente_controller import cliente_bp
from app.controllers.auth_controller import auth_bp
from app.controllers.cliente_controller import cliente_bp


def create_app():
    app = Flask(__name__)
    CORS(app)

    # Registro de rutas de la API
    app.register_blueprint(habitacion_bp)
    app.register_blueprint(reserva_bp)
    app.register_blueprint(factura_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(cliente_bp)
    app.register_blueprint(auth_bp)



    @app.route('/login')
    def login_page():
        return render_template('login.html')

    @app.route('/')
    def index():
        return render_template('index.html')

    return app


    