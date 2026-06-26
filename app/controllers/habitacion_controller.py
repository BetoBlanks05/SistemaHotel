from flask import Blueprint, jsonify, request
from app.repositories.habitacion_repository import HabitacionRepository

habitacion_bp = Blueprint('habitacion_bp', __name__)
repo = HabitacionRepository()


@habitacion_bp.route('/api/habitaciones/disponibles', methods=['GET'])
def listar_disponibles():
    try:
        habitaciones = repo.get_todas_disponibles()

        return jsonify({
            "status": "success",
            "total": len(habitaciones),
            "data": habitaciones
        }), 200
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "mensaje": f"Error al consultar disponibilidad: {str(e)}"
        }), 500


@habitacion_bp.route('/api/habitaciones', methods=['POST'])
def crear_habitacion():
    data = request.json
    
    # Validación preventiva
    if not data:
        return jsonify({
            "status": "error",
            "mensaje": "No se enviaron datos para crear la habitación"
        }), 400

    try:
        nueva = repo.crear_habitacion(data)

        return jsonify({
            "status": "success",
            "id_habitacion": nueva
        }), 201

    except Exception as e:
        return jsonify({
            "status": "error",
            "mensaje": str(e)
        }), 400


@habitacion_bp.route('/api/habitaciones', methods=['GET'])
def listar_todas():
    try:
        habitaciones = repo.get_todas()

        return jsonify({
            "status": "success",
            "total": len(habitaciones),
            "data": habitaciones
        }), 200

    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500


@habitacion_bp.route('/api/habitaciones/<int:id_habitacion>/estado', methods=['PUT'])
def cambiar_estado(id_habitacion):
    data = request.json
    if not data or 'estado' not in data:
        return jsonify({"status": "error", "mensaje": "Se requiere el campo 'estado'"}), 400

    nuevo = data.get('estado')
    try:
        exito, mensaje = repo.actualizar_estado(id_habitacion, nuevo)
        if exito:
            return jsonify({"status": "success", "mensaje": mensaje}), 200
        return jsonify({"status": "error", "mensaje": mensaje}), 400
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500


@habitacion_bp.route('/api/habitaciones/disponibilidad', methods=['GET'])
def disponibilidad():
    fecha_inicio = request.args.get('fecha_inicio')
    fecha_fin = request.args.get('fecha_fin')
    id_habitacion = request.args.get('id_habitacion')

    if not fecha_inicio or not fecha_fin:
        return jsonify({"status": "error", "mensaje": "Parametros 'fecha_inicio' y 'fecha_fin' son obligatorios"}), 400

    try:
        if id_habitacion:
            disponible = repo.disponibilidad_por_rango(fecha_inicio, fecha_fin, int(id_habitacion))
            return jsonify({"status": "success", "disponible": disponible}), 200

        disponibles = repo.disponibilidad_por_rango(fecha_inicio, fecha_fin)
        return jsonify({"status": "success", "total": len(disponibles), "data": disponibles}), 200

    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500


@habitacion_bp.route('/api/habitaciones/refresh', methods=['POST', 'GET'])
def refresh_estados():
    try:
        exito, mensaje = repo.refresh_estados()
        if exito:
            return jsonify({"status": "success", "mensaje": mensaje}), 200
        return jsonify({"status": "error", "mensaje": mensaje}), 500
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500