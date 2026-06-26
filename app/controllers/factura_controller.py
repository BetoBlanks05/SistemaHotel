from flask import Blueprint, request, jsonify
from app.services.facturacion_strategy import (
    CalculadoraFacturas,
    FacturacionIndividual,
    FacturacionEmpresa
)
from app.repositories.factura_repository import FacturaRepository
from app.repositories.empresa_repository import EmpresaRepository
from app.controllers.auth_controller import requiere_rol

factura_bp = Blueprint('factura_bp', __name__)
repo = FacturaRepository()
empresa_repo = EmpresaRepository()

@factura_bp.route('/api/facturas/generar', methods=['POST'])
@requiere_rol(['Administrador', 'Gerente', 'Recepcionista'])
def generar_factura():
    data = request.json

    if not data or not data.get('id_reserva'):
        return jsonify({"status": "error", "mensaje": "ID de reserva obligatorio para procesar la facturación."}), 400

    id_reserva = data.get('id_reserva')
    tipo_cliente = data.get('tipo', 'Individual')
    
    try:
        costo_habitacion = float(data.get('costo_habitacion', 0))
        dias = int(data.get('dias', 1))
        consumos = float(data.get('consumos', 0))
        descuento = 0.0

        # Implementación del Patrón Strategy: Selección dinámica del algoritmo de cálculo
        if tipo_cliente == 'Empresa':
            id_empresa = data.get('id_empresa')
            if id_empresa:
                empresa = empresa_repo.obtener_empresa(id_empresa)
                if empresa:
                    descuento = float(empresa['descuento'])
            estrategia = FacturacionEmpresa()
        else:
            estrategia = FacturacionIndividual()

        # Inyección de la estrategia en el contexto
        calculadora = CalculadoraFacturas(estrategia)
        monto_final = calculadora.ejecutar_calculo(costo_habitacion, dias, consumos, descuento)

        exito, resultado = repo.guardar_factura(id_reserva, monto_final, tipo_cliente)
        
        if exito:
            return jsonify({
                "status": "success",
                "data": {
                    "id_factura": resultado,
                    "id_reserva": id_reserva,
                    "monto_total": monto_final,
                    "estrategia_aplicada": tipo_cliente
                }
            }), 201

        return jsonify({"status": "error", "mensaje": resultado}), 500

    except ValueError as e:
        return jsonify({"status": "error", "mensaje": f"Error de formato en los datos financieros: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error interno del servidor: {str(e)}"}), 500


@factura_bp.route('/api/facturas', methods=['GET'])
@requiere_rol(['Administrador', 'Gerente'])
def listar_facturas():
    try:
        return jsonify({
            "status": "success",
            "data": repo.obtener_facturas()
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500


@factura_bp.route('/api/facturas/<int:id_factura>', methods=['GET'])
@requiere_rol(['Administrador', 'Gerente', 'Recepcionista'])
def obtener_factura(id_factura):
    try:
        factura = repo.obtener_factura(id_factura)
        if factura:
            return jsonify({"status": "success", "data": factura}), 200
        return jsonify({"status": "error", "mensaje": "Factura no localizada en el sistema."}), 404
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500


@factura_bp.route('/api/facturas/corte', methods=['GET'])
@requiere_rol(['Administrador', 'Gerente'])
def corte_facturacion():
    mes = request.args.get('mes')
    if not mes:
        return jsonify({"status": "error", "mensaje": "El parámetro 'mes' (YYYY-MM) es obligatorio."}), 400
    try:
        return jsonify({
            "status": "success",
            "data": repo.obtener_corte_mensual(mes)
        }), 200
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500