from app.db import DatabaseConnection

class DashboardRepository:
    def __init__(self):
        self.db = DatabaseConnection()

    def get_metricas(self):
        conexion = self.db.get_connection()
        if not conexion: return None
        try:
            cursor = conexion.cursor(dictionary=True)
            
            # Total y estado de habitaciones
            cursor.execute("SELECT estado, COUNT(*) as total FROM Habitaciones GROUP BY estado")
            estados_raw = cursor.fetchall()
            
            # Formateamos para fácil consumo en el frontend
            habitaciones = {"total": 0, "Disponibles": 0, "Ocupada": 0, "Mantenimiento": 0}
            for est in estados_raw:
                habitaciones[est['estado']] = est['total']
                habitaciones["total"] += est['total']

            # Reservas recientes
            query_recientes = """
                SELECT r.id_reserva, r.estado, h.numero as habitacion,
                       COALESCE(e.nombre, CONCAT(c.nombre, ' ', c.apellido)) as nombre_huesped
                FROM Reservas r
                JOIN Habitaciones h ON r.id_habitacion = h.id_habitacion
                LEFT JOIN Clientes c ON r.id_cliente = c.id_cliente
                LEFT JOIN Empresas e ON r.id_empresa = e.id_empresa
                ORDER BY r.id_reserva DESC LIMIT 5
            """
            cursor.execute(query_recientes)
            recientes = cursor.fetchall()

            return {
                "habitaciones": habitaciones,
                "reservas_recientes": recientes
            }
        finally:
            if conexion.is_connected():
                cursor.close()
                conexion.close()
        
    def get_reservas_activas(self):
            conexion = self.db.get_connection()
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
                    LEFT JOIN Clientes c ON r.id_cliente = c.id_cliente
                    JOIN Habitaciones h ON r.id_habitacion = h.id_habitacion
                    WHERE r.estado = 'Activa'
                    ORDER BY r.fecha_inicio DESC
                    LIMIT 5
                """
                cursor.execute(query)
                return cursor.fetchall()
            finally:
                cursor.close()
                conexion.close()