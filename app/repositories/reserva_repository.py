from app.db import DatabaseConnection
from datetime import datetime
from app.repositories.factura_repository import FacturaRepository
from app.repositories.consumo_repository import ConsumoRepository

class ReservaRepository:
    def __init__(self):
        self.db_manager = DatabaseConnection()

    def crear_reserva(self, id_cliente, id_habitacion, fecha_inicio, fecha_fin, id_empresa=None):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return False, "Error de conexión a la BD"

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            conexion.start_transaction()

            # 1. Verificamos que la habitación exista
            cursor.execute("SELECT estado FROM Habitaciones WHERE id_habitacion=%s FOR UPDATE", (id_habitacion,))
            habitacion = cursor.fetchone()

            if not habitacion:
                conexion.rollback()
                return False, "Habitación inexistente"

            # 2. Verificamos disponibilidad por rango de fechas (evita solapamiento)
            disponible, msg = self.verificar_disponibilidad(id_habitacion, fecha_inicio, fecha_fin)
            if not disponible:
                conexion.rollback()
                return False, msg

            # 3. Creamos la reserva
            query_reserva = """
                INSERT INTO Reservas 
                (id_cliente, id_empresa, id_habitacion, fecha_inicio, fecha_fin, estado)
                VALUES (%s, %s, %s, %s, %s, 'Activa')
            """
            cursor.execute(query_reserva, (id_cliente, id_empresa, id_habitacion, fecha_inicio, fecha_fin))
            id_reserva = cursor.lastrowid

            # 4. Marcamos la habitación como ocupada solo si la reserva incluye hoy
            cursor.execute(
                "UPDATE Habitaciones SET estado='Ocupada' WHERE id_habitacion=%s AND %s <= CURDATE() AND %s >= CURDATE()",
                (id_habitacion, fecha_inicio, fecha_fin)
            )

            conexion.commit()
            return True, id_reserva

        except Exception as e:
            if conexion and conexion.is_connected():
                conexion.rollback()
            return False, str(e)

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def finalizar_reserva(self, id_reserva):
        conexion = self.db_manager.get_connection()
        # Escudo protector añadido
        if not conexion:
            return False, "Error de conexión a la BD"
            
        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            conexion.start_transaction()

            # Candado para evitar que alguien más modifique esta reserva al mismo tiempo
            cursor.execute("SELECT id_habitacion FROM Reservas WHERE id_reserva=%s FOR UPDATE", (id_reserva,))
            reserva = cursor.fetchone()

            if not reserva:
                conexion.rollback()
                return False, "Reserva no encontrada"

            # Finalizamos la reserva y liberamos la habitación
            cursor.execute("UPDATE Reservas SET estado='Finalizada' WHERE id_reserva=%s", (id_reserva,))
            cursor.execute("UPDATE Habitaciones SET estado='Disponible' WHERE id_habitacion=%s", (reserva['id_habitacion'],))

            detalles = self.calcular_total_facturacion(id_reserva)
            if detalles is None:
                conexion.rollback()
                return False, "No se pudo calcular el total de la reserva", None

            cursor.execute("UPDATE Reservas SET estado='Finalizada' WHERE id_reserva=%s", (id_reserva,))
            cursor.execute("UPDATE Habitaciones SET estado='Disponible' WHERE id_habitacion=%s", (reserva['id_habitacion'],))

            conexion.commit()

            ok, factura_id = FacturaRepository().guardar_factura(id_reserva, detalles['monto'], detalles['tipo'])
            if not ok:
                return False, f"Check-out exitoso pero no se generó factura: {factura_id}", None

            return True, "Check-out exitoso", factura_id

        except Exception as e:
            if conexion and conexion.is_connected():
                conexion.rollback()
            return False, str(e), None

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def obtener_reserva_detalles(self, id_reserva):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return None

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT r.*, h.precio, h.numero AS numero_habitacion,
                       c.nombre AS nombre_cliente, e.descuento AS descuento_empresa
                FROM Reservas r
                JOIN Habitaciones h ON r.id_habitacion = h.id_habitacion
                LEFT JOIN Empresas e ON r.id_empresa = e.id_empresa
                LEFT JOIN Clientes c ON r.id_cliente = c.id_cliente
                WHERE r.id_reserva = %s
                """,
                (id_reserva,)
            )
            return cursor.fetchone()
        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def calcular_total_facturacion(self, id_reserva):
        detalles = self.obtener_reserva_detalles(id_reserva)
        if not detalles:
            return None

        fecha_inicio = detalles.get('fecha_inicio')
        fecha_fin = detalles.get('fecha_fin')
        if not fecha_inicio or not fecha_fin:
            return None

        dias = (fecha_fin - fecha_inicio).days
        if dias <= 0:
            dias = 1

        precio = float(detalles.get('precio') or 0)
        consumos = ConsumoRepository().sumar_consumos_por_reserva(id_reserva)
        descuento = float(detalles.get('descuento_empresa') or 0)
        tipo = 'Mensual' if detalles.get('id_empresa') else 'Individual'

        monto = precio * dias + consumos
        if tipo == 'Mensual' and descuento > 0:
            monto = monto * (1 - descuento / 100)

        return {
            'dias': dias,
            'consumos': consumos,
            'precio': precio,
            'descuento': descuento,
            'tipo': tipo,
            'monto': round(monto, 2)
        }

    def marcar_no_show_reserva(self, id_reserva):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return False, "Error de conexión a la BD", None

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            conexion.start_transaction()

            cursor.execute(
                "SELECT r.id_habitacion, r.id_empresa, h.precio "
                "FROM Reservas r "
                "JOIN Habitaciones h ON r.id_habitacion = h.id_habitacion "
                "WHERE r.id_reserva = %s FOR UPDATE",
                (id_reserva,)
            )
            reserva = cursor.fetchone()
            if not reserva:
                conexion.rollback()
                return False, "Reserva no encontrada", None

            cursor.execute("UPDATE Reservas SET estado='No-Show' WHERE id_reserva=%s", (id_reserva,))
            cursor.execute("UPDATE Habitaciones SET estado='Disponible' WHERE id_habitacion=%s", (reserva['id_habitacion'],))

            conexion.commit()

            monto = float(reserva.get('precio') or 0) * 1
            tipo = 'Mensual' if reserva.get('id_empresa') else 'Individual'
            ok, factura_id = FacturaRepository().guardar_factura(id_reserva, monto, tipo)
            if not ok:
                return False, f"No-Show registrado, pero no se generó factura: {factura_id}", None

            return True, "No-Show procesado", factura_id

        except Exception as e:
            if conexion and conexion.is_connected():
                conexion.rollback()
            return False, str(e), None

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def obtener_activas(self):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return []

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            query = """
                SELECT r.id_reserva, r.fecha_inicio, r.fecha_fin, h.numero AS habitacion, 
                       COALESCE(c.nombre, 'Empresa') AS nombre
                FROM Reservas r
                JOIN Habitaciones h ON r.id_habitacion = h.id_habitacion
                LEFT JOIN Clientes c ON r.id_cliente = c.id_cliente
                WHERE r.estado = 'Activa'
            """
            cursor.execute(query)
            return cursor.fetchall()

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def obtener_reservas_por_cliente(self, id_cliente):
        conexion = self.db_manager.get_connection()
        if not conexion:
            return []

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            query = """
                SELECT r.id_reserva, r.fecha_inicio, r.fecha_fin, r.estado,
                       h.numero AS habitacion, h.tipo AS tipo_habitacion, h.precio
                FROM Reservas r
                JOIN Habitaciones h ON r.id_habitacion = h.id_habitacion
                WHERE r.id_cliente = %s
                ORDER BY r.fecha_inicio DESC
            """
            cursor.execute(query, (id_cliente,))
            return cursor.fetchall()

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def cancelar_reserva(self, id_reserva):
        conexion = self.db_manager.get_connection()
        # Escudo protector añadido
        if not conexion:
            return False, "Error de conexión a la BD"
            
        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            conexion.start_transaction()

            cursor.execute("SELECT id_habitacion FROM Reservas WHERE id_reserva=%s FOR UPDATE", (id_reserva,))
            reserva = cursor.fetchone()

            if not reserva:
                conexion.rollback()
                return False, "No existe la reserva"

            # Cancelamos la reserva y liberamos la habitación
            cursor.execute("UPDATE Reservas SET estado='Cancelada' WHERE id_reserva=%s", (id_reserva,))
            cursor.execute("UPDATE Habitaciones SET estado='Disponible' WHERE id_habitacion=%s", (reserva['id_habitacion'],))

            conexion.commit()
            return True, "Reserva cancelada"

        except Exception as e:
            if conexion and conexion.is_connected():
                conexion.rollback()
            return False, str(e)

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def historial_reservas(self):
        conexion = self.db_manager.get_connection()
        # Escudo protector añadido
        if not conexion:
            return []
            
        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            cursor.execute("SELECT * FROM Reservas ORDER BY id_reserva DESC")
            return cursor.fetchall()
        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def verificar_disponibilidad(self, id_habitacion, fecha_inicio, fecha_fin, exclude_reserva_id=None):
        """
        Retorna (True, '') si la habitación está disponible en el rango dado.
        Si hay conflicto, retorna (False, mensaje).
        """
        conexion = self.db_manager.get_connection()
        if not conexion:
            return False, "Error de conexión a la BD"

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)

            query = """
                SELECT id_reserva, fecha_inicio, fecha_fin
                FROM Reservas
                WHERE id_habitacion = %s
                  AND estado = 'Activa'
                  AND NOT (fecha_fin < %s OR fecha_inicio > %s)
            """

            params = [id_habitacion, fecha_inicio, fecha_fin]
            if exclude_reserva_id:
                query += " AND id_reserva != %s"
                params.append(exclude_reserva_id)

            cursor.execute(query, tuple(params))
            conflicto = cursor.fetchone()

            if conflicto:
                return False, "Ya existe una reserva activa que solapa esas fechas"

            return True, ""

        except Exception as e:
            if conexion and conexion.is_connected():
                conexion.rollback()
            return False, str(e)

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def modificar_reserva(self, id_reserva, nuevos_datos: dict):
        """
        Permite modificar `id_habitacion`, `fecha_inicio`, `fecha_fin` de una reserva.
        Realiza comprobaciones de disponibilidad y mantiene estados de habitaciones.
        """
        conexion = self.db_manager.get_connection()
        if not conexion:
            return False, "Error de conexión a la BD"

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            conexion.start_transaction()

            cursor.execute("SELECT * FROM Reservas WHERE id_reserva=%s FOR UPDATE", (id_reserva,))
            reserva = cursor.fetchone()

            if not reserva:
                conexion.rollback()
                return False, "Reserva no encontrada"

            # Valores actuales
            old_habitacion = reserva['id_habitacion']
            new_habitacion = nuevos_datos.get('id_habitacion', old_habitacion)
            new_inicio = nuevos_datos.get('fecha_inicio', reserva['fecha_inicio'])
            new_fin = nuevos_datos.get('fecha_fin', reserva['fecha_fin'])

            # Verificamos disponibilidad en la nueva habitación/fechas excluyendo esta reserva
            disponible, msg = self.verificar_disponibilidad(new_habitacion, new_inicio, new_fin, exclude_reserva_id=id_reserva)
            if not disponible:
                conexion.rollback()
                return False, msg

            # Actualizamos la reserva
            cursor.execute(
                "UPDATE Reservas SET id_habitacion=%s, fecha_inicio=%s, fecha_fin=%s WHERE id_reserva=%s",
                (new_habitacion, new_inicio, new_fin, id_reserva)
            )

            # Si cambió la habitación, intentamos liberar la anterior y marcar la nueva según fecha actual
            if old_habitacion != new_habitacion:
                # Liberar habitación antigua si no tiene reservas activas para hoy
                cursor.execute(
                    "UPDATE Habitaciones SET estado='Disponible' WHERE id_habitacion=%s AND NOT EXISTS (SELECT 1 FROM Reservas r WHERE r.id_habitacion=%s AND r.estado='Activa' AND r.fecha_inicio <= CURDATE() AND r.fecha_fin >= CURDATE())",
                    (old_habitacion, old_habitacion)
                )

                # Marcar nueva habitación ocupada si la reserva incluye hoy
                cursor.execute(
                    "UPDATE Habitaciones SET estado='Ocupada' WHERE id_habitacion=%s AND %s <= CURDATE() AND %s >= CURDATE()",
                    (new_habitacion, new_inicio, new_fin)
                )

            conexion.commit()
            return True, "Reserva modificada"

        except Exception as e:
            if conexion and conexion.is_connected():
                conexion.rollback()
            return False, str(e)

        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()

    def procesar_no_shows_y_facturar(self):
        """Marca reservas como No-Show (si la fecha de inicio ya pasó) y genera factura automática de una noche.
        Retorna un dict con resumen de acciones realizadas.
        """
        conexion = self.db_manager.get_connection()
        if not conexion:
            return {"error": "Error de conexión"}

        cursor = None
        factura_repo = FacturaRepository()
        resumen = {"procesadas": 0, "facturas_generadas": 0, "errores": []}

        try:
            cursor = conexion.cursor(dictionary=True)

            # Seleccionamos reservas activas cuya fecha de inicio ya quedó atrás
            query = """
                SELECT r.id_reserva, r.id_habitacion, r.id_empresa, r.id_cliente, h.precio
                FROM Reservas r
                JOIN Habitaciones h ON r.id_habitacion = h.id_habitacion
                WHERE r.estado = 'Activa' AND r.fecha_inicio < CURDATE()
            """
            cursor.execute(query)
            filas = cursor.fetchall()

            for fila in filas:
                id_res = fila['id_reserva']
                id_hab = fila['id_habitacion']
                id_emp = fila.get('id_empresa')
                precio = float(fila.get('precio') or 0)

                try:
                    # Marcamos No-Show y liberamos habitación en una transacción
                    conexion.start_transaction()
                    cursor.execute("UPDATE Reservas SET estado='No-Show' WHERE id_reserva=%s", (id_res,))
                    cursor.execute("UPDATE Habitaciones SET estado='Disponible' WHERE id_habitacion=%s", (id_hab,))
                    conexion.commit()
                    resumen['procesadas'] += 1

                    # Generamos factura automática: cobramos 1 noche por defecto
                    monto = precio * 1
                    tipo = 'Mensual' if id_emp else 'Individual'
                    ok, res = factura_repo.guardar_factura(id_res, monto, tipo)
                    if ok:
                        resumen['facturas_generadas'] += 1
                    else:
                        resumen['errores'].append({"id_reserva": id_res, "error_factura": res})

                except Exception as e:
                    if conexion and conexion.is_connected():
                        conexion.rollback()
                    resumen['errores'].append({"id_reserva": id_res, "error": str(e)})

            return resumen
        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()