from app.db import DatabaseConnection
from app.repositories.habitacion_repository import HabitacionRepository

class DashboardRepository:
    def __init__(self):
        self.db = DatabaseConnection()
        self.hab_repo = HabitacionRepository()

    def get_metricas(self):
        self.hab_repo.refresh_estados()
        
        conexion = self.db.get_connection()
        if not conexion:
            return None
            
        cursor = None

        try:
            cursor = conexion.cursor(dictionary=True)

            # Habitaciones por estado
            cursor.execute("""
                SELECT estado, COUNT(*) as total
                FROM Habitaciones
                GROUP BY estado
            """)
            estados_raw = cursor.fetchall()

            habitaciones = {
                "total": 0,
                "Disponible": 0,
                "Ocupada": 0,
                "Mantenimiento": 0
            }

            for est in estados_raw:
                habitaciones[est['estado']] = est['total']
                habitaciones["total"] += est['total']

            # Reservas recientes
            cursor.execute("""
                SELECT
                    r.id_reserva,
                    r.estado,
                    h.numero AS habitacion,
                    COALESCE(
                        e.nombre,
                        CONCAT(c.nombre, ' ', c.apellido)
                    ) AS nombre_huesped
                FROM Reservas r
                JOIN Habitaciones h
                    ON r.id_habitacion = h.id_habitacion
                LEFT JOIN Clientes c
                    ON r.id_cliente = c.id_cliente
                LEFT JOIN Empresas e
                    ON r.id_empresa = e.id_empresa
                ORDER BY r.id_reserva DESC
                LIMIT 5
            """)
            recientes = cursor.fetchall()

            # Total clientes
            cursor.execute("SELECT COUNT(*) AS total FROM Clientes")
            clientes = cursor.fetchone()['total']

            # Total empresas
            cursor.execute("SELECT COUNT(*) AS total FROM Empresas")
            empresas = cursor.fetchone()['total']

            # Total facturas
            cursor.execute("SELECT COUNT(*) AS total FROM Facturas")
            facturas = cursor.fetchone()['total']

            # Ingresos acumulados
            cursor.execute("SELECT IFNULL(SUM(monto_total), 0) AS total FROM Facturas")
            ingresos = cursor.fetchone()['total']

            return {
                "habitaciones": habitaciones,
                "reservas_recientes": recientes,
                "clientes": clientes,
                "empresas": empresas,
                "facturas": facturas,
                "ingresos": float(ingresos)
            }

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def get_reservas_activas(self):
        conexion = self.db.get_connection()
        cursor = None

        try:
            cursor = conexion.cursor(dictionary=True)

            query = """
                SELECT
                    r.id_reserva,
                    COALESCE(c.nombre, 'Huésped Genérico') AS nombre,
                    h.numero AS habitacion,
                    r.fecha_inicio,
                    r.estado
                FROM Reservas r
                LEFT JOIN Clientes c
                    ON r.id_cliente = c.id_cliente
                JOIN Habitaciones h
                    ON r.id_habitacion = h.id_habitacion
                WHERE r.estado = 'Activa'
                ORDER BY r.fecha_inicio DESC
                LIMIT 5
            """

            cursor.execute(query)
            return cursor.fetchall()

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def reporte_ocupacion(self):
        self.hab_repo.refresh_estados()
        conexion = self.db.get_connection()
        cursor = None

        try:
            cursor = conexion.cursor(dictionary=True)

            cursor.execute("""
                SELECT
                    estado,
                    COUNT(*) AS cantidad
                FROM Habitaciones
                GROUP BY estado
            """)

            return cursor.fetchall()

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()