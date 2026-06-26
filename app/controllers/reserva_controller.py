from flask import Blueprint, request, jsonify
from app.repositories.reserva_repository import ReservaRepository

reserva_bp = Blueprint('reserva_bp', __name__)
repo = ReservaRepository()

@reserva_bp.route('/api/reservas', methods=['POST'])
def crear_reserva():
    data = request.json
    
    # Validación de que no nos manden un request vacío
    campos_requeridos = ['id_cliente', 'id_habitacion', 'fecha_inicio', 'fecha_fin']
    if not data or not all(k in data for k in campos_requeridos):
        return jsonify({"status": "error", "mensaje": "Faltan datos obligatorios"}), 400

    # Extraemos los datos, soportando id_empresa como opcional
    exito, resultado = repo.crear_reserva(
        id_cliente=data['id_cliente'],
        id_habitacion=data['id_habitacion'],
        fecha_inicio=data['fecha_inicio'],
        fecha_fin=data['fecha_fin'],
        id_empresa=data.get('id_empresa')
    )

    if exito:
        return jsonify({
            "status": "success", 
            "mensaje": "Reserva creada exitosamente", 
            "id_reserva": resultado
        }), 201
    else:
        return jsonify({
            "status": "error", 
            "mensaje": f"Error al crear reserva: {resultado}"
        }), 500
    
@reserva_bp.route('/api/reservas/<int:id_reserva>/checkout', methods=['PUT'])
def checkout_reserva(id_reserva):
    exito, mensaje = repo.finalizar_reserva(id_reserva)

    if exito:
        return jsonify({
            "status": "success", 
            "mensaje": mensaje,
            "id_reserva": id_reserva
        }), 200
    else:
        return jsonify({
            "status": "error", 
            "mensaje": mensaje
        }), 400
    
@reserva_bp.route('/api/reservas/activas', methods=['GET'])
def listar_activas():
    activas = repo.obtener_activas()
    return jsonify({
        "status": "success", 
        "total": len(activas), 
        "data": activas
    }), 200