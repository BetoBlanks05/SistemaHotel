from flask import Blueprint, request, jsonify
from app.repositories.consumo_repository import ConsumoRepository
from app.controllers.auth_controller import requiere_rol

consumo_bp = Blueprint('consumo_bp', __name__)
repo = ConsumoRepository()

@consumo_bp.route('/api/consumos/<int:id_reserva>', methods=['GET'])
@requiere_rol(['Administrador', 'Gerente', 'Recepcionista', 'Usuario'])
def obtener_consumos(id_reserva):
    try:
        consumos = repo.obtener_consumos_por_reserva(id_reserva)
        return jsonify({
            "status": "success",
            "total": len(consumos),
            "data": consumos
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500

@consumo_bp.route('/api/consumos', methods=['POST'])
@requiere_rol(['Administrador', 'Gerente', 'Recepcionista', 'Usuario'])
def crear_consumo():
    data = request.json
    if not data or not data.get('id_reserva') or not data.get('descripcion') or data.get('monto') is None:
        return jsonify({"status": "error", "mensaje": "Datos incompletos para registrar el consumo"}), 400

    try:
        monto = float(data.get('monto'))
    except ValueError:
        return jsonify({"status": "error", "mensaje": "El monto debe ser numérico"}), 400

    tipo = data.get('tipo', 'Otro')
    exito, resultado = repo.registrar_consumo(
        data.get('id_reserva'), 
        data.get('descripcion'), 
        monto, 
        tipo
    )
    if exito:
        return jsonify({"status": "success", "id_consumo": resultado}), 201
        
    return jsonify({"status": "error", "mensaje": resultado}), 500