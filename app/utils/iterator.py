from typing import List, Any, Dict

class ReporteIterator:
    """Implementación del patrón Iterator para la navegación abstracta de datos en reportes."""
    def __init__(self, coleccion: List[Dict[str, Any]]):
        self._coleccion = coleccion
        self._posicion = 0

    def has_next(self) -> bool:
        return self._posicion < len(self._coleccion)

    def next(self) -> Dict[str, Any]:
        if self.has_next():
            elemento = self._coleccion[self._posicion]
            self._posicion += 1
            return elemento
        raise StopIteration("No hay más elementos en la colección de reporte.")

    def reset(self):
        self._posicion = 0

    def total_elementos(self) -> int:
        return len(self._coleccion)