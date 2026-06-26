from flask import Blueprint, request, jsonify
from app.services.facturacion_strategy import (
    CalculadoraFacturas,
    FacturacionIndividual,
    FacturacionEmpresa
)
from app.repositories.factura_repository import FacturaRepository
from app.repositories.empresa_repository import EmpresaRepository

factura_bp = Blueprint('factura_bp', __name__)
repo = FacturaRepository()
empresa_repo = EmpresaRepository()

@factura_bp.route('/api/facturas/generar', methods=['POST'])
def generar_factura():
    data = request.json

    if not data or not data.get('id_reserva'):
        return jsonify({"status": "error", "mensaje": "Debe indicar una reserva válida"}), 400

    tipo_cliente = data.get('tipo', 'Individual')
    id_reserva = data.get('id_reserva')

    # Blindaje contra errores de tipo (ej: letras en lugar de números)
    try:
        costo_habitacion = float(data.get('costo_habitacion', 0))
        dias = int(data.get('dias', 1))
        consumos = float(data.get('consumos', 0))
        # Si no se envía descuento y es empresa con id_empresa, obtenemos el descuento de la empresa
        if data.get('descuento') is not None:
            descuento = float(data.get('descuento', 0))
        else:
            descuento = 0.0
            if tipo_cliente == 'Empresa' and data.get('id_empresa'):
                emp = empresa_repo.obtener_empresa(data.get('id_empresa'))
                if emp:
                    descuento = float(emp.get('descuento', 0) or 0)
                else:
                    return jsonify({"status": "error", "mensaje": "Empresa no encontrada para aplicar descuento"}), 400
    except ValueError:
        return jsonify({"status": "error", "mensaje": "Los valores monetarios o días deben ser numéricos"}), 400

    # Patrón Strategy
    if tipo_cliente == 'Empresa':
        calculadora = CalculadoraFacturas(FacturacionEmpresa())
    else:
        calculadora = CalculadoraFacturas(FacturacionIndividual())

    monto_final = calculadora.ejecutar_calculo(costo_habitacion, dias, consumos, descuento)

    exito, resultado = repo.guardar_factura(id_reserva, monto_final, tipo_cliente)

    if exito:
        return jsonify({
            "status": "success",
            "mensaje": "Factura generada correctamente",
            "detalle": {
                "id_factura": resultado,
                "id_reserva": id_reserva,
                "monto_total": monto_final,
                "estrategia_aplicada": tipo_cliente
            }
        }), 201

    return jsonify({"status": "error", "mensaje": resultado}), 500


@factura_bp.route('/api/facturas', methods=['GET'])
def listar_facturas():
    try:
        return jsonify({
            "status": "success",
            "data": repo.obtener_facturas()
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500


@factura_bp.route('/api/facturas/<int:id_factura>', methods=['GET'])
def obtener_factura(id_factura):
    try:
        factura = repo.obtener_factura(id_factura)
        if factura:
            return jsonify({"status": "success", "data": factura}), 200
        return jsonify({"status": "error", "mensaje": "Factura no encontrada"}), 404
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500


@factura_bp.route('/api/facturas/corte', methods=['GET'])
def corte_facturacion():
    mes = request.args.get('mes')
    if not mes:
        return jsonify({"status": "error", "mensaje": "Debe indicar el mes en formato YYYY-MM"}), 400

    try:
        resumen = repo.obtener_corte_mensual(mes)
        return jsonify({"status": "success", "mes": mes, "data": resumen}), 200
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500