from flask import Blueprint, request, jsonify
from app.repositories.empresa_repository import EmpresaRepository

empresa_bp = Blueprint('empresa_bp', __name__)
repo = EmpresaRepository()

@empresa_bp.route('/api/empresas', methods=['GET'])
def listar_empresas():
    try:
        return jsonify({
            "status": "success",
            "data": repo.listar_empresas()
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500

@empresa_bp.route('/api/empresas', methods=['POST'])
def crear_empresa():
    data = request.json
    required = ['nombre', 'rfc']
    if not data or not all(data.get(k) for k in required):
        return jsonify({"status": "error", "mensaje": "Los campos 'nombre' y 'rfc' son obligatorios"}), 400

    exito, resultado = repo.registrar_empresa(data)
    if exito:
        return jsonify({"status": "success", "id_empresa": resultado}), 201

    return jsonify({"status": "error", "mensaje": resultado}), 500
