from app.db import DatabaseConnection

class ConsumoRepository:
    def __init__(self):
        self.db_manager = DatabaseConnection()

    def obtener_consumos_por_reserva(self, id_reserva):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return []

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            # Intentar obtener con tipo, si falla (columna no existe), obtener sin tipo
            try:
                cursor.execute(
                    "SELECT id_consumo, id_reserva, tipo, descripcion, monto, fecha "
                    "FROM Consumos WHERE id_reserva = %s ORDER BY fecha DESC",
                    (id_reserva,)
                )
            except:
                # Si la columna tipo no existe, obtener sin ella
                cursor.execute(
                    "SELECT id_consumo, id_reserva, 'Otro' as tipo, descripcion, monto, fecha "
                    "FROM Consumos WHERE id_reserva = %s ORDER BY fecha DESC",
                    (id_reserva,)
                )
            
            return cursor.fetchall()
        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def registrar_consumo(self, id_reserva, descripcion, monto, tipo='Otro'):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return False, "Error de conexión"

        cursor = None
        try:
            cursor = conexion.cursor()
            cursor.execute(
                "SELECT id_reserva FROM Reservas WHERE id_reserva = %s",
                (id_reserva,)
            )
            if not cursor.fetchone():
                return False, "Reserva no encontrada"

            # Intentar insertar con tipo, si falla (columna no existe), insertar sin tipo
            try:
                cursor.execute(
                    "INSERT INTO Consumos (id_reserva, descripcion, monto, tipo) VALUES (%s, %s, %s, %s)",
                    (id_reserva, descripcion, monto, tipo)
                )
            except:
                # Si la columna tipo no existe, insertar sin ella
                cursor.execute(
                    "INSERT INTO Consumos (id_reserva, descripcion, monto) VALUES (%s, %s, %s)",
                    (id_reserva, descripcion, monto)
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

    def sumar_consumos_por_reserva(self, id_reserva):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return 0.0

        cursor = None
        try:
            cursor = conexion.cursor()
            cursor.execute(
                "SELECT IFNULL(SUM(monto), 0) FROM Consumos WHERE id_reserva = %s",
                (id_reserva,)
            )
            resultado = cursor.fetchone()
            return float(resultado[0] or 0.0)
        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()
