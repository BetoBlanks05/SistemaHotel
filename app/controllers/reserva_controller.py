from flask import Blueprint, request, jsonify
from app.repositories.reserva_repository import ReservaRepository

reserva_bp = Blueprint('reserva_bp', __name__)
repo = ReservaRepository()

@reserva_bp.route('/api/reservas', methods=['POST'])
def crear_reserva():
    data = request.json
    campos_requeridos = ['id_cliente', 'id_habitacion', 'fecha_inicio', 'fecha_fin']

    if not data or not all(k in data for k in campos_requeridos):
        return jsonify({
            "status": "error",
            "mensaje": "Faltan datos obligatorios"
        }), 400

    try:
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

        return jsonify({"status": "error", "mensaje": f"Error al crear reserva: {resultado}"}), 400
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error interno: {str(e)}"}), 500


@reserva_bp.route('/api/reservas/<int:id_reserva>/checkout', methods=['PUT'])
def checkout_reserva(id_reserva):
    try:
        exito, mensaje, factura_id = repo.finalizar_reserva(id_reserva)
        if exito:
            return jsonify({
                "status": "success",
                "mensaje": mensaje,
                "id_reserva": id_reserva,
                "id_factura": factura_id
            }), 200
        return jsonify({"status": "error", "mensaje": mensaje}), 400
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error interno: {str(e)}"}), 500


@reserva_bp.route('/api/reservas/<int:id_reserva>/noshow', methods=['PUT'])
def marcar_no_show(id_reserva):
    try:
        exito, mensaje, factura_id = repo.marcar_no_show_reserva(id_reserva)
        if exito:
            return jsonify({
                "status": "success",
                "mensaje": mensaje,
                "id_reserva": id_reserva,
                "id_factura": factura_id
            }), 200
        return jsonify({"status": "error", "mensaje": mensaje}), 400
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error interno: {str(e)}"}), 500


@reserva_bp.route('/api/reservas/activas', methods=['GET'])
def listar_activas():
    try:
        activas = repo.obtener_activas()
        return jsonify({
            "status": "success",
            "total": len(activas),
            "data": activas
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500


@reserva_bp.route('/api/clientes/<int:id_cliente>/reservas', methods=['GET'])
def reservas_por_cliente(id_cliente):
    try:
        reservas = repo.obtener_reservas_por_cliente(id_cliente)
        return jsonify({
            "status": "success",
            "total": len(reservas),
            "data": reservas
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500


@reserva_bp.route('/api/reservas/<int:id_reserva>/cancelar', methods=['PUT'])
def cancelar(id_reserva):
    try:
        exito, mensaje = repo.cancelar_reserva(id_reserva)
        if exito:
            return jsonify({"status": "success", "mensaje": mensaje}), 200
        return jsonify({"status": "error", "mensaje": mensaje}), 400
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error interno: {str(e)}"}), 500


@reserva_bp.route('/api/reservas/historial', methods=['GET'])
def historial():
    try:
        return jsonify({
            "status": "success",
            "data": repo.historial_reservas()
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500


@reserva_bp.route('/api/reservas/<int:id_reserva>', methods=['PUT'])
def modificar(id_reserva):
    data = request.json

    if not data:
        return jsonify({"status": "error", "mensaje": "No se enviaron datos para modificar"}), 400

    try:
        exito, mensaje = repo.modificar_reserva(id_reserva, data)

        if exito:
            return jsonify({"status": "success", "mensaje": mensaje}), 200

        return jsonify({"status": "error", "mensaje": mensaje}), 400

    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error interno: {str(e)}"}), 500