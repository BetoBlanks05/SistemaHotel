from flask import Blueprint, request, jsonify
from app.repositories.cliente_repository import ClienteRepository
from app.controllers.auth_controller import requiere_rol

cliente_bp = Blueprint('cliente_bp', __name__)
repo = ClienteRepository()

@cliente_bp.route('/api/clientes', methods=['POST'])
@requiere_rol(['Administrador', 'Gerente', 'Recepcionista'])
def guardar_cliente():
    try:
        id_nuevo = repo.registrar_cliente(request.json)

        return jsonify({
            "status": "success",
            "id": id_nuevo
        }), 201

    except Exception as e:
        return jsonify({
            "status": "error",
            "mensaje": str(e)
        }), 400


@cliente_bp.route('/api/clientes', methods=['GET'])
@requiere_rol(['Administrador', 'Gerente', 'Recepcionista'])
def listar_clientes():
    return jsonify({
        "status": "success",
        "data": repo.obtener_clientes()
    }), 200


@cliente_bp.route('/api/clientes/<int:id_cliente>', methods=['PUT'])
@requiere_rol(['Administrador', 'Gerente', 'Recepcionista'])
def editar_cliente(id_cliente):
    data = request.json
    if not data:
        return jsonify({"status": "error", "mensaje": "No se enviaron datos"}), 400

    try:
        exito, mensaje = repo.modificar_cliente(id_cliente, data)
        if exito:
            return jsonify({"status": "success", "mensaje": mensaje}), 200
        return jsonify({"status": "error", "mensaje": mensaje}), 400
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500

@cliente_bp.route('/api/clientes/<int:id_cliente>', methods=['DELETE'])
@requiere_rol(['Administrador', 'Gerente'])
def eliminar_cliente(id_cliente):
    try:
        exito, mensaje = repo.eliminar_cliente(id_cliente)
        if exito:
            return jsonify({"status": "success", "mensaje": mensaje}), 200
        return jsonify({"status": "error", "mensaje": mensaje}), 400
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500