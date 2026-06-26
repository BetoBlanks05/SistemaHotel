from flask import Blueprint, request, jsonify
from app.repositories.usuario_repository import UsuarioRepository

auth_bp = Blueprint('auth_bp', __name__)
repo = UsuarioRepository()

@auth_bp.route('/api/login', methods=['POST'])
def login():
    data = request.json
    usuario = repo.verificar_credenciales(data.get('correo'), data.get('password'))
    
    if usuario:
        return jsonify({"status": "success", "usuario": usuario}), 200
    return jsonify({"status": "error", "mensaje": "Credenciales inválidas"}), 401