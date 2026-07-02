from app.db import DatabaseConnection

class ClienteRepository:
    def __init__(self):
        self.db_manager = DatabaseConnection()

    def registrar_cliente(self, datos):
        conexion = self.db_manager.get_connection()
        cursor = None

        try:
            cursor = conexion.cursor()

            # Validación mínima de tarjeta (Luhn)
            tarjeta = datos.get('tarjeta')
            if not tarjeta or not self._validar_tarjeta(tarjeta):
                raise ValueError('Número de tarjeta inválido')

            tipo = datos.get('tipo', 'Individual')

            query = """
                INSERT INTO Clientes
                (nombre, apellido, correo, telefono, tarjeta, tipo)
                VALUES (%s, %s, %s, %s, %s, %s)
            """

            # Usamos .get() para evitar KeyErrors si algún dato no viene
            cursor.execute(query, (
                datos.get('nombre'),
                datos.get('apellido'),
                datos.get('correo'),
                datos.get('telefono'),
                tarjeta,
                tipo
            ))

            conexion.commit()
            return cursor.lastrowid
            
        except Exception as e:
            # Si algo falla en el INSERT, deshacemos los cambios pendientes
            if conexion and conexion.is_connected():
                conexion.rollback()
            raise e # Relanzamos el error para que lo atrape el controlador

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def obtener_clientes(self):
        conexion = self.db_manager.get_connection()
        cursor = None

        try:
            cursor = conexion.cursor(dictionary=True)

            cursor.execute("""
                SELECT
                    id_cliente,
                    nombre,
                    apellido,
                    correo,
                    telefono,
                    tarjeta,
                    tipo
                FROM Clientes
                ORDER BY id_cliente
            """)

            return cursor.fetchall()
        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def verificar_cliente(self, correo, tarjeta):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return None

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            query = "SELECT id_cliente, nombre, apellido, correo, telefono, tipo FROM Clientes WHERE correo=%s AND tarjeta=%s"
            cursor.execute(query, (correo, tarjeta))
            return cursor.fetchone()
        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def modificar_cliente(self, id_cliente, datos):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return False, "Error de conexión"

        cursor = None
        try:
            cursor = conexion.cursor()

            # Si se envía tarjeta, validar
            if 'tarjeta' in datos and not self._validar_tarjeta(datos.get('tarjeta')):
                return False, 'Número de tarjeta inválido'

            # Construir update dinámico
            campos = []
            params = []
            for k in ('nombre','apellido','correo','telefono','tarjeta','tipo'):
                if k in datos:
                    campos.append(f"{k}=%s")
                    params.append(datos.get(k))

            if not campos:
                return False, 'No hay campos para actualizar'

            params.append(id_cliente)
            query = f"UPDATE Clientes SET {', '.join(campos)} WHERE id_cliente=%s"
            cursor.execute(query, tuple(params))
            conexion.commit()
            return True, 'Cliente actualizado'

        except Exception as e:
            if conexion and conexion.is_connected():
                conexion.rollback()
            return False, str(e)

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def _validar_tarjeta(self, numero: str) -> bool:
        """Implementación del algoritmo de Luhn para validar el número de tarjeta."""
        if not numero or not numero.isdigit():
            return False
        digits = [int(d) for d in numero[::-1]]
        total = 0
        for i, d in enumerate(digits):
            if i % 2 == 1:
                d *= 2
                if d > 9:
                    d -= 9
            total += d
        return total % 10 == 0

    def eliminar_cliente(self, id_cliente):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return False, "Error de conexión"

        cursor = None
        try:
            cursor = conexion.cursor()
            cursor.execute("DELETE FROM Clientes WHERE id_cliente = %s", (id_cliente,))
            if cursor.rowcount == 0:
                return False, "Cliente no encontrado"
            conexion.commit()
            return True, "Cliente eliminado exitosamente"
        except Exception as e:
            if conexion and conexion.is_connected():
                conexion.rollback()
            return False, str(e)
        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()
        