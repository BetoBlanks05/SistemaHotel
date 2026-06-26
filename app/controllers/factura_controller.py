from flask import Blueprint, request, jsonify
from app.services.facturacion_strategy import CalculadoraFacturas, FacturacionIndividual, FacturacionEmpresa
from app.repositories.factura_repository import FacturaRepository

factura_bp = Blueprint('factura_bp', __name__)
repo = FacturaRepository()

@factura_bp.route('/api/facturas/generar', methods=['POST'])
def generar_factura():
    data = request.json

    tipo_cliente = data.get('tipo', 'Individual')
    costo_habitacion = float(data.get('costo_habitacion', 0))
    dias = int(data.get('dias', 1))
    consumos = float(data.get('consumos', 0))
    descuento = float(data.get('descuento', 0.0))
    id_reserva = data.get('id_reserva')

    # Aplicamos el Patrón Strategy dependiendo del tipo de cliente
    if tipo_cliente == 'Empresa':
        calculadora = CalculadoraFacturas(FacturacionEmpresa())
    else:
        calculadora = CalculadoraFacturas(FacturacionIndividual())

    # Ejecutamos la lógica de negocio
    monto_final = calculadora.ejecutar_calculo(costo_habitacion, dias, consumos, descuento)

    # Guardamos en la base de datos
    exito, resultado = repo.guardar_factura(id_reserva, monto_final, 'Individual')

    if exito:
        return jsonify({
            "status": "success",
            "mensaje": "Factura generada",
            "detalle": {
                "id_factura": resultado,
                "id_reserva": id_reserva,
                "monto_total": monto_final,
                "estrategia_aplicada": tipo_cliente
            }
        }), 201
    else:
        return jsonify({"status": "error", "mensaje": resultado}), 500