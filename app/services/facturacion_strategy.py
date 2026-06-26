from abc import ABC, abstractmethod

# Interfaz base
class EstrategiaFacturacion(ABC):
    @abstractmethod
    def calcular_total(self, costo_habitacion, dias, consumos, descuento=0.0):
        pass

# Estrategia 1: Cliente normal
class FacturacionIndividual(EstrategiaFacturacion):
    def calcular_total(self, costo_habitacion, dias, consumos, descuento=0.0):
        # No aplica descuento
        subtotal_habitacion = costo_habitacion * dias
        return subtotal_habitacion + consumos

# Estrategia 2: Cliente corporativo (Empresa)
class FacturacionEmpresa(EstrategiaFacturacion):
    def calcular_total(self, costo_habitacion, dias, consumos, descuento=0.0):
        # Aplica el porcentaje de descuento sobre la habitación
        subtotal_habitacion = (costo_habitacion * dias) 
        ahorro = subtotal_habitacion * (descuento / 100)
        total_habitacion = subtotal_habitacion - ahorro
        return total_habitacion + consumos
    
class CalculadoraFacturas:
    def __init__(self, estrategia: EstrategiaFacturacion):
        self.estrategia = estrategia

    def ejecutar_calculo(self, costo_habitacion, dias, consumos, descuento=0.0):
        return self.estrategia.calcular_total(costo_habitacion, dias, consumos, descuento)