from flask import Blueprint, jsonify, request
from app.services.hotel_facade import HotelFacade

habitacion_bp = Blueprint('habitacion_bp', __name__)
facade = HotelFacade()

@habitacion_bp.route('/api/habitaciones/disponibles', methods=['GET'])
def listar_disponibles():
    # Parámetros opcionales enviados desde el filtro del Dashboard
    estado_filtro = request.args.get('estado')
    tipo_filtro = request.args.get('tipo')
    
    try:
        # La fachada resuelve la consulta sobre el universo de 300 habitaciones
        habitaciones = facade.obtener_filtros_habitaciones(estado_filtro, tipo_filtro)

        return jsonify({
            "status": "success",
            "total": len(habitaciones),
            "data": habitaciones
        }), 200
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "mensaje": f"Fallo al consultar el inventario de habitaciones: {str(e)}"
        }), 500

@habitacion_bp.route('/api/habitaciones/disponibilidad', methods=['GET'])
def disponibilidad():
    fecha_inicio = request.args.get('fecha_inicio')
    fecha_fin = request.args.get('fecha_fin')
    id_habitacion = request.args.get('id_habitacion')

    if not fecha_inicio or not fecha_fin:
        return jsonify({"status": "error", "mensaje": "Parámetros 'fecha_inicio' y 'fecha_fin' obligatorios."}), 400

    try:
        if id_habitacion:
            # Delegar al repositorio a través de la fachada
            disponible, msg = facade.reserva_repo.verificar_disponibilidad(int(id_habitacion), fecha_inicio, fecha_fin)
            return jsonify({"status": "success", "disponible": disponible, "mensaje": msg}), 200

        # Para búsquedas de disponibilidad general en fechas
        disponibles = facade.habitacion_repo.disponibilidad_por_rango(fecha_inicio, fecha_fin)
        return jsonify({"status": "success", "total": len(disponibles), "data": disponibles}), 200

    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500