from flask import Blueprint, jsonify
from app.repositories.habitacion_repository import HabitacionRepository

habitacion_bp = Blueprint('habitacion_bp', __name__)
repo = HabitacionRepository()

@habitacion_bp.route('/api/habitaciones/disponibles', methods=['GET'])
def listar_disponibles():
    habitaciones = repo.get_todas_disponibles()
    return jsonify({
        "status": "success",
        "total": len(habitaciones),
        "data": habitaciones
    }), 200