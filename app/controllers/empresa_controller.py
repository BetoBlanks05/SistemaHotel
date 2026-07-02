from flask import Blueprint, request, jsonify
from app.repositories.empresa_repository import EmpresaRepository
from app.controllers.auth_controller import requiere_rol

empresa_bp = Blueprint('empresa_bp', __name__)
repo = EmpresaRepository()

@empresa_bp.route('/api/empresas', methods=['GET'])
@requiere_rol(['Administrador', 'Gerente', 'Recepcionista'])
def listar_empresas():
    try:
        return jsonify({
            "status": "success",
            "data": repo.listar_empresas()
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500

@empresa_bp.route('/api/empresas', methods=['POST'])
@requiere_rol(['Administrador', 'Gerente'])
def crear_empresa():
    data = request.json
    required = ['nombre', 'rfc']
    if not data or not all(data.get(k) for k in required):
        return jsonify({"status": "error", "mensaje": "Los campos 'nombre' y 'rfc' son obligatorios"}), 400

    exito, resultado = repo.registrar_empresa(data)
    if exito:
        return jsonify({"status": "success", "id_empresa": resultado}), 201
    return jsonify({"status": "error", "mensaje": resultado}), 500

@empresa_bp.route('/api/empresas/<int:id_empresa>', methods=['PUT'])
@requiere_rol(['Administrador', 'Gerente'])
def editar_empresa(id_empresa):
    data = request.json
    if not data:
        return jsonify({"status": "error", "mensaje": "No se enviaron datos"}), 400

    try:
        exito, mensaje = repo.modificar_empresa(id_empresa, data)
        if exito:
            return jsonify({"status": "success", "mensaje": mensaje}), 200
        return jsonify({"status": "error", "mensaje": mensaje}), 400
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500