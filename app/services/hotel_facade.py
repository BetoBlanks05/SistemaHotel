from app.repositories.reserva_repository import ReservaRepository
from app.repositories.habitacion_repository import HabitacionRepository
from app.repositories.cliente_repository import ClienteRepository
from app.repositories.empresa_repository import EmpresaRepository
from app.utils.iterator import ReporteIterator

class HotelFacade:
    """Fachada unificada para simplificar las interacciones complejas del backend."""
    def __init__(self):
        self.reserva_repo = ReservaRepository()
        self.habitacion_repo = HabitacionRepository()
        self.cliente_repo = ClienteRepository()
        self.empresa_repo = EmpresaRepository()

    def verificar_y_reservar(self, id_cliente: int, id_habitacion: int, fecha_inicio: str, fecha_fin: str, id_empresa: int = None):
        """Encapsula las validaciones previas antes de asentar un registro de reserva."""
        # 1. Validar disponibilidad de la habitación en el rango de fechas
        disponible, msg = self.reserva_repo.verificar_disponibilidad(id_habitacion, fecha_inicio, fecha_fin)
        if not disponible:
            return False, f"Habitación no disponible: {msg}"

        # 2. Ejecutar la creación de la reserva delegando al repositorio analizado
        exito, resultado = self.reserva_repo.crear_reserva(
            id_cliente=id_cliente,
            id_habitacion=id_habitacion,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            id_empresa=id_empresa
        )
        return exito, resultado

    def obtener_historial_reporte(self) -> ReporteIterator:
        """Obtiene las reservas y las encapsula dentro de un Iterator."""
        datos_crudos = self.reserva_repo.historial_reservas()
        return ReporteIterator(datos_crudos)

    def obtener_filtros_habitaciones(self, estado_filtro: str = None, tipo_filtro: str = None):
        """Filtra el inventario de las 300 habitaciones según los criterios solicitados."""
        conexion = self.habitacion_repo.db_manager.get_connection()
        if not conexion:
            return []
        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            query = "SELECT id_habitacion, numero, tipo, fumador, precio, estado FROM Habitaciones WHERE 1=1"
            params = []
            
            if estado_filtro:
                query += " AND estado = %s"
                params.append(estado_filtro)
            if tipo_filtro:
                query += " AND tipo = %s"
                params.append(tipo_filtro)
                
            query += " ORDER BY CAST(numero AS UNSIGNED) ASC"
            cursor.execute(query, tuple(params))
            return cursor.fetchall()
        finally:
            if cursor:
                cursor.close()
            if conexion and conexion.is_connected():
                conexion.close()