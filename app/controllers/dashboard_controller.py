from flask import Blueprint, jsonify
from app.repositories.dashboard_repository import DashboardRepository

dashboard_bp = Blueprint('dashboard_bp', __name__)
repo = DashboardRepository()

@dashboard_bp.route('/api/dashboard', methods=['GET'])
def resumen_operativo():
    datos = repo.get_metricas()
    if datos:
        return jsonify({
            "status": "success", 
            "data": datos
        }), 200
    else:
        return jsonify({
            "status": "error", 
            "mensaje": "Error al obtener métricas del servidor"
        }), 500