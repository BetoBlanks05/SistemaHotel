from flask import Blueprint, request, jsonify
from app.repositories.reserva_repository import ReservaRepository
from app.controllers.auth_controller import requiere_rol

reserva_bp = Blueprint('reserva_bp', __name__)
repo = ReservaRepository()

@reserva_bp.route('/api/reservas', methods=['POST'])
@requiere_rol(['Administrador', 'Gerente', 'Recepcionista', 'Usuario'])
def crear_reserva():
    data = request.json
    campos_requeridos = ['id_cliente', 'id_habitacion', 'fecha_inicio', 'fecha_fin']

    if not data or not all(k in data for k in campos_requeridos):
        return jsonify({
            "status": "error",
            "mensaje": "Faltan datos obligatorios para asentar la reserva."
        }), 400

    try:
        # Validación de tipos de datos antes de interactuar con el repositorio
        id_cliente = int(data['id_cliente'])
        id_habitacion = int(data['id_habitacion'])
        fecha_inicio = str(data['fecha_inicio'])
        fecha_fin = str(data['fecha_fin'])
        id_empresa = int(data['id_empresa']) if data.get('id_empresa') else None

        exito, resultado = repo.crear_reserva(
            id_cliente=id_cliente,
            id_habitacion=id_habitacion,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            id_empresa=id_empresa
        )

        if exito:
            return jsonify({
                "status": "success",
                "mensaje": "Reserva creada exitosamente",
                "id_reserva": resultado
            }), 201

        return jsonify({
            "status": "error", 
            "mensaje": f"Error al crear reserva: {resultado}"
        }), 400
    except ValueError:
        return jsonify({
            "status": "error",
            "mensaje": "Los identificadores de cliente y habitación deben ser valores numéricos válidos."
        }), 400
    except Exception as e:
        return jsonify({
            "status": "error",
            "mensaje": f"Error interno en el servidor: {str(e)}"
        }), 500


@reserva_bp.route('/api/reservas', methods=['GET'])
@requiere_rol(['Administrador', 'Gerente', 'Recepcionista'])
def listar_activas():
    try:
        reservas = repo.obtener_activas()
        return jsonify({
            "status": "success",
            "data": reservas
        }), 200
    except Exception as e:
        return jsonify({
            "status": "error",
            "mensaje": f"Error al obtener reservas activas: {str(e)}"
        }), 500


@reserva_bp.route('/api/reservas/<int:id_reserva>/checkout', methods=['PUT'])
@requiere_rol(['Administrador', 'Gerente', 'Recepcionista'])
def checkout(id_reserva):
    try:
        resultado = repo.finalizar_reserva(id_reserva)
        exito = resultado[0]
        mensaje = resultado[1]
        factura_id = resultado[2] if len(resultado) > 2 else None

        if exito:
            return jsonify({
                "status": "success",
                "mensaje": mensaje,
                "id_factura": factura_id
            }), 200
        return jsonify({
            "status": "error",
            "mensaje": mensaje
        }), 400
    except Exception as e:
        return jsonify({
            "status": "error",
            "mensaje": f"Error interno al procesar check-out: {str(e)}"
        }), 500


@reserva_bp.route('/api/reservas/<int:id_reserva>/cancelar', methods=['PUT'])
@requiere_rol(['Administrador', 'Gerente', 'Recepcionista', 'Usuario'])
def cancelar(id_reserva):
    try:
        exito, mensaje = repo.cancelar_reserva(id_reserva)
        if exito:
            return jsonify({
                "status": "success",
                "mensaje": mensaje
            }), 200
        return jsonify({
            "status": "error",
            "mensaje": mensaje
        }), 400
    except Exception as e:
        return jsonify({
            "status": "error",
            "mensaje": f"Error interno al procesar la cancelación: {str(e)}"
        }), 500


@reserva_bp.route('/api/reservas/historial', methods=['GET'])
@requiere_rol(['Administrador', 'Gerente', 'Usuario'])
def historial():
    try:
        reservas = repo.historial_reservas()
        return jsonify({
            "status": "success",
            "data": reservas
        }), 200
    except Exception as e:
        return jsonify({
            "status": "error",
            "mensaje": f"Error al recuperar el historial: {str(e)}"
        }), 500


@reserva_bp.route('/api/reservas/<int:id_reserva>', methods=['PUT'])
@requiere_rol(['Administrador', 'Gerente'])
def modificar(id_reserva):
    data = request.json
    if not data:
        return jsonify({
            "status": "error",
            "mensaje": "No se enviaron datos para efectuar la modificación."
        }), 400

    try:
        exito, resultado = repo.modificar_reserva(id_reserva, data)
        if exito:
            return jsonify({
                "status": "success",
                "mensaje": "Reserva modificada correctamente."
            }), 200
        return jsonify({
            "status": "error",
            "mensaje": resultado
        }), 400
    except Exception as e:
        return jsonify({
            "status": "error",
            "mensaje": f"Error de servidor al modificar la reserva: {str(e)}"
        }), 500