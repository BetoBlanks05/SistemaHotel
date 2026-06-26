from app.db import DatabaseConnection

class HabitacionRepository:
    def __init__(self):
        self.db_manager = DatabaseConnection()

    def get_todas_disponibles(self):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return []

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            query = """
                SELECT
                    id_habitacion,
                    numero,
                    tipo,
                    precio
                FROM Habitaciones
                WHERE estado = 'Disponible'
            """
            cursor.execute(query)
            return cursor.fetchall()

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def crear_habitacion(self, datos):
        conexion = self.db_manager.get_connection()
        cursor = None

        try:
            cursor = conexion.cursor()
            query = """
                INSERT INTO Habitaciones
                (numero, tipo, fumador, precio, estado)
                VALUES (%s, %s, %s, %s, %s)
            """
            
            # Usamos .get() con valores por defecto seguros
            cursor.execute(
                query,
                (
                    datos.get('numero'),
                    datos.get('tipo'),
                    datos.get('fumador', False),
                    datos.get('precio'),
                    datos.get('estado', 'Disponible')
                )
            )

            conexion.commit()
            return cursor.lastrowid

        except Exception as e:
            if conexion and conexion.is_connected():
                conexion.rollback()
            raise e  # Relanzamos el error para que el controlador lo maneje

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def get_todas(self):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return []

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            query = """
                SELECT id_habitacion, numero, tipo, precio, estado, fumador
                FROM Habitaciones
                ORDER BY id_habitacion
            """
            cursor.execute(query)
            return cursor.fetchall()

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def actualizar_estado(self, id_habitacion, nuevo_estado):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return False, "Error de conexión"

        cursor = None
        try:
            cursor = conexion.cursor()
            cursor.execute("UPDATE Habitaciones SET estado=%s WHERE id_habitacion=%s", (nuevo_estado, id_habitacion))
            conexion.commit()
            return True, "Estado actualizado"

        except Exception as e:
            if conexion and conexion.is_connected():
                conexion.rollback()
            return False, str(e)

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def disponibilidad_por_rango(self, fecha_inicio, fecha_fin, id_habitacion=None):
        """Si se proporciona id_habitacion, devuelve True/False. Si no, devuelve lista de habitaciones disponibles."""
        conexion = self.db_manager.get_connection()
        if not conexion:
            return False if id_habitacion else []

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)

            if id_habitacion:
                query = """
                    SELECT 1 FROM Reservas
                    WHERE id_habitacion=%s AND estado='Activa'
                      AND NOT (fecha_fin < %s OR fecha_inicio > %s)
                    LIMIT 1
                """
                cursor.execute(query, (id_habitacion, fecha_inicio, fecha_fin))
                conflicto = cursor.fetchone()
                return (False if conflicto else True)

            # Si no hay id, devolvemos habitaciones disponibles en el rango
            query = """
                SELECT h.id_habitacion, h.numero, h.tipo, h.precio
                FROM Habitaciones h
                WHERE NOT EXISTS (
                    SELECT 1 FROM Reservas r
                    WHERE r.id_habitacion = h.id_habitacion
                      AND r.estado='Activa'
                      AND NOT (r.fecha_fin < %s OR r.fecha_inicio > %s)
                ) AND h.estado != 'Mantenimiento'
            """
            cursor.execute(query, (fecha_inicio, fecha_fin))
            return cursor.fetchall()

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def refresh_estados(self):
        """Actualiza el estado de las habitaciones según reservas activas para la fecha actual."""
        conexion = self.db_manager.get_connection()
        if not conexion:
            return False, "Error de conexión"

        cursor = None
        try:
            cursor = conexion.cursor()
            # Si hay una reserva activa que incluye hoy -> Ocupada
            # Si estado es Mantenimiento, se conserva
            query = """
                UPDATE Habitaciones h SET estado =
                CASE
                    WHEN EXISTS (
                        SELECT 1 FROM Reservas r
                        WHERE r.id_habitacion = h.id_habitacion
                          AND r.estado='Activa'
                          AND r.fecha_inicio <= CURDATE()
                          AND r.fecha_fin >= CURDATE()
                    ) THEN 'Ocupada'
                    WHEN h.estado = 'Mantenimiento' THEN 'Mantenimiento'
                    ELSE 'Disponible'
                END
            """
            cursor.execute(query)
            conexion.commit()
            return True, "Estados actualizados"

        except Exception as e:
            if conexion and conexion.is_connected():
                conexion.rollback()
            return False, str(e)

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()