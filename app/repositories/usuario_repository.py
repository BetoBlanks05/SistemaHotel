from app.db import DatabaseConnection

class UsuarioRepository:
    def __init__(self):
        self.db_manager = DatabaseConnection()

    def verificar_credenciales(self, correo, password):
        conexion = self.db_manager.get_connection()
        
        # Validamos que la conexión exista antes de continuar
        if not conexion:
            return None

        cursor = None
        try:
            # Usamos dictionary=True para que el controlador pueda convertirlo a JSON fácilmente
            cursor = conexion.cursor(dictionary=True)
            
            # Buscamos que coincidan tanto el correo como la contraseña exacta
            query = "SELECT id_usuario, nombre, rol FROM Usuarios WHERE correo = %s AND password = %s"
            cursor.execute(query, (correo, password))
            
            return cursor.fetchone()
            
        except Exception as e:
            # Si hay un error de sintaxis o caída, devolvemos None para que el controlador maneje el rechazo
            return None
            
        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()