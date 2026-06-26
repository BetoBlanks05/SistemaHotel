from app.db import DatabaseConnection

class UsuarioRepository:
    def __init__(self):
        self.db_manager = DatabaseConnection()

    def verificar_credenciales(self, correo, password):
        conexion = self.db_manager.get_connection()
        try:
            cursor = conexion.cursor(dictionary=True)
            query = "SELECT id_usuario, nombre, rol FROM Usuarios WHERE correo = %s AND password = %s"
            cursor.execute(query, (correo, password))
            return cursor.fetchone()
        finally:
            if conexion.is_connected():
                cursor.close()
                conexion.close()