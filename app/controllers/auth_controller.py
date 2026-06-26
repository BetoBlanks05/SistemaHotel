from flask import Blueprint, request, jsonify
from functools import wraps
from app.repositories.usuario_repository import UsuarioRepository
from app.repositories.cliente_repository import ClienteRepository

auth_bp = Blueprint('auth_bp', __name__)
repo = UsuarioRepository()
cliente_repo = ClienteRepository()

def requiere_rol(roles_permitidos):
    """
    Decorador para restringir el acceso a rutas según el rol del usuario o cliente.
    Espera los headers 'X-User-Role' y 'X-User-Id' en cada petición fetch.
    """
    def decorador(f):
        @wraps(f)
        def funcion_decorada(*args, **kwargs):
            rol_actual = request.headers.get('X-User-Role')
            id_actual = request.headers.get('X-User-Id')

            if not rol_actual or not id_actual:
                return jsonify({
                    "status": "error", 
                    "mensaje": "Acceso denegado. Credenciales de sesión ausentes en la petición."
                }), 401

            if rol_actual not in roles_permitidos:
                return jsonify({
                    "status": "error", 
                    "mensaje": "Acceso denegado. Permisos insuficientes para realizar esta acción."
                }), 403

            return f(*args, **kwargs)
        return funcion_decorada
    return decorador


@auth_bp.route('/api/login', methods=['POST'])
def login():
    data = request.json
    if not data or not data.get('correo') or not data.get('password'):
        return jsonify({
            "status": "error", 
            "mensaje": "El correo y la contraseña son obligatorios"
        }), 400

    usuario = repo.verificar_credenciales(data.get('correo'), data.get('password'))
    
    if usuario:
        return jsonify({
            "status": "success", 
            "usuario": {
                "id_usuario": usuario['id_usuario'],
                "nombre": usuario['nombre'],
                "rol": usuario['rol']  # Administrador, Gerente o Recepcionista
            }
        }), 200
        
    return jsonify({"status": "error", "mensaje": "Credenciales inválidas"}), 401


@auth_bp.route('/api/cliente/login', methods=['POST'])
def cliente_login():
    data = request.json
    if not data or not data.get('correo') or not data.get('tarjeta'):
        return jsonify({
            "status": "error", 
            "mensaje": "Correo y número de tarjeta son obligatorios"
        }), 400

    cliente = cliente_repo.verificar_cliente(data.get('correo'), data.get('tarjeta'))
    if cliente:
        return jsonify({
            "status": "success", 
            "cliente": {
                "id_cliente": cliente['id_cliente'],
                "nombre": cliente['nombre'],
                "apellido": cliente['apellido'],
                "rol": "Usuario"  # Forzamos mapeo de rol para el control UI unificado
            }
        }), 200

    return jsonify({"status": "error", "mensaje": "Datos de acceso incorrectos o tarjeta inválida"}), 401