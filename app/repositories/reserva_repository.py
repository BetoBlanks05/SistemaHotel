from app.db import DatabaseConnection

class ReservaRepository:
    def __init__(self):
        self.db_manager = DatabaseConnection()

    def crear_reserva(self, id_cliente, id_habitacion, fecha_inicio, fecha_fin, id_empresa=None):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return False, "Error de conexión a la BD"

        try:
            cursor = conexion.cursor()
            conexion.start_transaction()
            query_reserva = """
                INSERT INTO Reservas (id_cliente, id_empresa, id_habitacion, fecha_inicio, fecha_fin, estado)
                VALUES (%s, %s, %s, %s, %s, 'Activa')
            """
            cursor.execute(query_reserva, (id_cliente, id_empresa, id_habitacion, fecha_inicio, fecha_fin))
            id_reserva = cursor.lastrowid
            query_habitacion = "UPDATE Habitaciones SET estado = 'Ocupada' WHERE id_habitacion = %s"
            cursor.execute(query_habitacion, (id_habitacion,))
            conexion.commit()
            return True, id_reserva
            
        except Exception as e:
            conexion.rollback()
            return False, str(e)
            
        finally:
            if conexion.is_connected():
                cursor.close()
                conexion.close()
    
    def finalizar_reserva(self, id_reserva):
            conexion = self.db_manager.get_connection()
            try:
                cursor = conexion.cursor(dictionary=True)
                conexion.start_transaction()
                cursor.execute("SELECT id_habitacion FROM Reservas WHERE id_reserva = %s", (id_reserva,))
                reserva = cursor.fetchone()
                
                if not reserva:
                    return False, "Reserva no encontrada"

                id_hab = reserva['id_habitacion']
                cursor.execute("UPDATE Reservas SET estado = 'Finalizada' WHERE id_reserva = %s", (id_reserva,))
                cursor.execute("UPDATE Habitaciones SET estado = 'Disponible' WHERE id_habitacion = %s", (id_hab,))

                conexion.commit()
                return True, "Check-out exitoso"
            except Exception as e:
                conexion.rollback()
                return False, str(e)
            finally:
                cursor.close()
                conexion.close()
    
    def obtener_activas(self):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return []

        try:
            cursor = conexion.cursor(dictionary=True)
            query = """
                SELECT r.id_reserva, r.fecha_inicio, r.fecha_fin, h.numero as habitacion, 
                       COALESCE(c.nombre, 'Empresa') as nombre
                FROM Reservas r
                JOIN Habitaciones h ON r.id_habitacion = h.id_habitacion
                LEFT JOIN Clientes c ON r.id_cliente = c.id_cliente
                WHERE r.estado = 'Activa'
            """
            cursor.execute(query)
            return cursor.fetchall()
        finally:
            if conexion.is_connected():
                cursor.close()
                conexion.close()