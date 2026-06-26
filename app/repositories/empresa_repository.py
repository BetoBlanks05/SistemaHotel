from app.db import DatabaseConnection

class EmpresaRepository:
    def __init__(self):
        self.db_manager = DatabaseConnection()

    def obtener_empresa(self, id_empresa):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return None

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            cursor.execute(
                "SELECT id_empresa, nombre, descuento FROM Empresas WHERE id_empresa = %s",
                (id_empresa,)
            )
            return cursor.fetchone()
        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def listar_empresas(self):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return []

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            cursor.execute("SELECT id_empresa, nombre, rfc, correo, telefono, descuento FROM Empresas ORDER BY id_empresa DESC")
            return cursor.fetchall()
        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def registrar_empresa(self, datos):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return False, "Error de conexión"

        cursor = None
        try:
            cursor = conexion.cursor()
            cursor.execute(
                "INSERT INTO Empresas (nombre, rfc, correo, telefono, descuento) VALUES (%s, %s, %s, %s, %s)",
                (
                    datos.get('nombre'),
                    datos.get('rfc'),
                    datos.get('correo'),
                    datos.get('telefono'),
                    datos.get('descuento', 0)
                )
            )
            conexion.commit()
            return True, cursor.lastrowid
        except Exception as e:
            if conexion and conexion.is_connected():
                conexion.rollback()
            return False, str(e)
        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()
