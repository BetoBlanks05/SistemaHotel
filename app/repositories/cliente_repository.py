from app.db import DatabaseConnection

class ClienteRepository:
    def __init__(self):
        self.db_manager = DatabaseConnection()

    def registrar_cliente(self, datos):
        conexion = self.db_manager.get_connection()
        try:
            cursor = conexion.cursor()
            query = """INSERT INTO Clientes (nombre, apellido, correo, telefono, tarjeta_credito) 
                       VALUES (%s, %s, %s, %s, %s)"""
            cursor.execute(query, (
                datos['nombre'], 
                datos['apellido'], 
                datos['correo'], 
                datos['telefono'], 
                datos['tarjeta']
            ))
            conexion.commit()
            return cursor.lastrowid
        finally:
            cursor.close()
            conexion.close()