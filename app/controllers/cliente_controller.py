from flask import Blueprint, request, jsonify
from app.repositories.cliente_repository import ClienteRepository

cliente_bp = Blueprint('cliente_bp', __name__)
repo = ClienteRepository()

@cliente_bp.route('/api/clientes', methods=['POST'])
def guardar_cliente():
    try:
        id_nuevo = repo.registrar_cliente(request.json)
        return jsonify({"status": "success", "id": id_nuevo}), 201
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 400