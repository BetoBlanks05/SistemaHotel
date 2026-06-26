from app.db import DatabaseConnection

class FacturaRepository:
    def __init__(self):
        self.db_manager = DatabaseConnection()

    def guardar_factura(self, id_reserva, monto_total, tipo):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return False, "Error de conexión"

        try:
            cursor = conexion.cursor()
            query = """
                INSERT INTO Facturas (id_reserva, monto_total, tipo)
                VALUES (%s, %s, %s)
            """
            cursor.execute(query, (id_reserva, monto_total, tipo))
            id_factura = cursor.lastrowid
            conexion.commit()
            return True, id_factura
        except Exception as e:
            conexion.rollback()
            return False, str(e)
        finally:
            if conexion.is_connected():
                cursor.close()
                conexion.close()