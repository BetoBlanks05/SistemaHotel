from flask import Blueprint, jsonify
from app.repositories.dashboard_repository import DashboardRepository
from app.controllers.auth_controller import requiere_rol

dashboard_bp = Blueprint('dashboard_bp', __name__)
repo = DashboardRepository()

@dashboard_bp.route('/api/dashboard', methods=['GET'])
@requiere_rol(['Administrador', 'Gerente', 'Recepcionista'])
def resumen_operativo():
    try:
        datos = repo.get_metricas()
        if datos:
            return jsonify({
                "status": "success",
                "data": datos
            }), 200
        return jsonify({
            "status": "error",
            "mensaje": "No se encontraron métricas"
        }), 404
    except Exception as e:
        return jsonify({
            "status": "error",
            "mensaje": f"Error del servidor: {str(e)}"
        }), 500

@dashboard_bp.route('/api/reportes/ocupacion', methods=['GET'])
@requiere_rol(['Administrador', 'Gerente'])
def reporte_ocupacion():
    try:
        datos = repo.reporte_ocupacion()
        return jsonify({
            "status": "success",
            "data": datos
        }), 200
    except Exception as e:
        return jsonify({
            "status": "error",
            "mensaje": f"Error al generar el reporte: {str(e)}"
        }), 500