from app.db import DatabaseConnection

class HabitacionRepository:
    def __init__(self):
        # Obtenemos la instancia del Singleton
        self.db_manager = DatabaseConnection()

    def get_todas_disponibles(self):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return []

        try:
            cursor = conexion.cursor(dictionary=True)
            query = "SELECT id_habitacion, numero, tipo, precio FROM Habitaciones WHERE estado = 'Disponible'"
            cursor.execute(query)
            resultado = cursor.fetchall()
            return resultado
        finally:
            # Siempre se libera la conexión de vuelta al pool
            if conexion.is_connected():
                cursor.close()
                conexion.close()