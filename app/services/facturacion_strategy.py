from abc import ABC, abstractmethod

# Interfaz base
class EstrategiaFacturacion(ABC):
    @abstractmethod
    def calcular_total(self, costo_habitacion: float, dias: int, consumos: float, descuento: float = 0.0) -> float:
        pass

# Estrategia 1: Cliente normal
class FacturacionIndividual(EstrategiaFacturacion):
    def calcular_total(self, costo_habitacion: float, dias: int, consumos: float, descuento: float = 0.0) -> float:
        # Validación de escudo: no permitimos valores negativos
        if dias < 0 or costo_habitacion < 0 or consumos < 0:
            raise ValueError("Los días, costo de habitación y consumos no pueden ser negativos.")
            
        # No aplica descuento
        subtotal_habitacion = costo_habitacion * dias
        return subtotal_habitacion + consumos

# Estrategia 2: Cliente corporativo (Empresa)
class FacturacionEmpresa(EstrategiaFacturacion):
    def calcular_total(self, costo_habitacion: float, dias: int, consumos: float, descuento: float = 0.0) -> float:
        # Validación de escudo extendida
        if dias < 0 or costo_habitacion < 0 or consumos < 0 or descuento < 0:
            raise ValueError("Los valores calculables no pueden ser negativos.")
            
        # Aplica el porcentaje de descuento sobre la habitación
        subtotal_habitacion = (costo_habitacion * dias) 
        ahorro = subtotal_habitacion * (descuento / 100.0)
        total_habitacion = subtotal_habitacion - ahorro
        return total_habitacion + consumos
    
class CalculadoraFacturas:
    def __init__(self, estrategia: EstrategiaFacturacion):
        self.estrategia = estrategia

    def ejecutar_calculo(self, costo_habitacion: float, dias: int, consumos: float, descuento: float = 0.0) -> float:
        return self.estrategia.calcular_total(costo_habitacion, dias, consumos, descuento)