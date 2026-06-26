from app.db import DatabaseConnection

class FacturaRepository:
    def __init__(self):
        self.db_manager = DatabaseConnection()

    def guardar_factura(self, id_reserva, monto_total, tipo):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return False, "Error de conexión"

        cursor = None
        try:
            cursor = conexion.cursor()

            # Verificar que la reserva exista
            cursor.execute(
                "SELECT id_reserva FROM Reservas WHERE id_reserva = %s",
                (id_reserva,)
            )
            reserva = cursor.fetchone()

            if not reserva:
                return False, "La reserva no existe"

            query = """
                INSERT INTO Facturas (id_reserva, monto_total, tipo)
                VALUES (%s, %s, %s)
            """
            cursor.execute(query, (id_reserva, monto_total, tipo))
            
            id_factura = cursor.lastrowid
            conexion.commit()

            return True, id_factura

        except Exception as e:
            # Protegemos el rollback en caso de error
            if conexion and conexion.is_connected():
                conexion.rollback()
            return False, str(e)

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def obtener_facturas(self):
        conexion = self.db_manager.get_connection()
        cursor = None
        
        try:
            cursor = conexion.cursor(dictionary=True)
            query = """
                SELECT
                    f.id_factura,
                    f.fecha,
                    f.monto_total,
                    f.tipo,
                    f.id_reserva,
                    r.id_cliente,
                    r.id_empresa,
                    h.numero AS habitacion
                FROM Facturas f
                JOIN Reservas r ON f.id_reserva = r.id_reserva
                LEFT JOIN Habitaciones h ON r.id_habitacion = h.id_habitacion
                ORDER BY f.id_factura DESC
            """
            cursor.execute(query)
            return cursor.fetchall()

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def obtener_corte_mensual(self, mes):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return []

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            query = """
                SELECT
                    COALESCE(e.nombre, 'Directo') AS empresa,
                    COUNT(*) AS facturas_generadas,
                    SUM(f.monto_total) AS monto_total
                FROM Facturas f
                JOIN Reservas r ON f.id_reserva = r.id_reserva
                LEFT JOIN Empresas e ON r.id_empresa = e.id_empresa
                WHERE DATE_FORMAT(f.fecha, '%Y-%m') = %s
                GROUP BY empresa
                ORDER BY monto_total DESC
            """
            cursor.execute(query, (mes,))
            return cursor.fetchall()
        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def obtener_factura(self, id_factura):
        conexion = self.db_manager.get_connection()
        cursor = None
        
        try:
            cursor = conexion.cursor(dictionary=True)
            query = """
                SELECT
                    f.id_factura,
                    f.fecha,
                    f.monto_total,
                    f.tipo,
                    f.id_reserva
                FROM Facturas f
                WHERE f.id_factura = %s
            """
            cursor.execute(query, (id_factura,))
            return cursor.fetchone()

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()