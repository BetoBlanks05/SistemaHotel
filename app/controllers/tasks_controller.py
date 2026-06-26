from flask import Blueprint, jsonify
from app.repositories.reserva_repository import ReservaRepository
from app.controllers.auth_controller import requiere_rol

tasks_bp = Blueprint('tasks_bp', __name__)
repo = ReservaRepository()

@tasks_bp.route('/api/tasks/no_show', methods=['POST'])
@requiere_rol(['Administrador', 'Gerente'])
def procesar_no_shows():
    try:
        resultado = repo.procesar_no_shows_y_facturar()
        if resultado.get('error'):
            return jsonify({"status": "error", "mensaje": resultado['error']}), 500
        return jsonify({"status": "success", "data": resultado}), 200
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500