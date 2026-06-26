from flask import Blueprint, request, jsonify
from app.repositories.usuario_repository import UsuarioRepository
from app.repositories.cliente_repository import ClienteRepository

auth_bp = Blueprint('auth_bp', __name__)
repo = UsuarioRepository()
cliente_repo = ClienteRepository()

@auth_bp.route('/api/login', methods=['POST'])
def login():
    data = request.json
    
    # 1. Validación preventiva de datos
    if not data or not data.get('correo') or not data.get('password'):
        return jsonify({
            "status": "error", 
            "mensaje": "El correo y la contraseña son obligatorios"
        }), 400

    # 2. Verificación en base de datos
    usuario = repo.verificar_credenciales(data.get('correo'), data.get('password'))
    
    # 3. Respuesta
    if usuario:
        return jsonify({"status": "success", "usuario": usuario}), 200
        
    return jsonify({"status": "error", "mensaje": "Credenciales inválidas"}), 401


@auth_bp.route('/api/cliente/login', methods=['POST'])
def cliente_login():
    data = request.json
    if not data or not data.get('correo') or not data.get('tarjeta'):
        return jsonify({"status": "error", "mensaje": "Correo y número de tarjeta son obligatorios"}), 400

    cliente = cliente_repo.verificar_cliente(data.get('correo'), data.get('tarjeta'))
    if cliente:
        return jsonify({"status": "success", "cliente": cliente}), 200

    return jsonify({"status": "error", "mensaje": "Cliente no encontrado o datos incorrectos"}), 401