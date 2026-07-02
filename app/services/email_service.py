class EmailService:
    @staticmethod
    def send_email(to_address, subject, body):
        """
        Mock email service for development/school project.
        Prints the email to the console instead of sending via SMTP.
        """
        print("="*50)
        print("📩 EMAIL ENVIADO")
        print(f"PARA: {to_address}")
        print(f"ASUNTO: {subject}")
        print("-" * 50)
        print(body)
        print("="*50)
        return True

    @staticmethod
    def notify_reserva_creada(correo, nombre_cliente, numero_reserva, fecha_inicio, fecha_fin):
        asunto = f"Confirmación de Reserva #{numero_reserva} - Grand Hotel"
        cuerpo = (
            f"Hola {nombre_cliente},\n\n"
            f"Tu reserva en el Grand Hotel ha sido confirmada.\n"
            f"Número de Reserva: #{numero_reserva}\n"
            f"Check-in: {fecha_inicio}\n"
            f"Check-out: {fecha_fin}\n\n"
            f"¡Esperamos darte la bienvenida pronto!"
        )
        return EmailService.send_email(correo, asunto, cuerpo)

    @staticmethod
    def notify_factura_generada(correo, nombre_cliente, numero_factura, monto):
        asunto = f"Factura #{numero_factura} Generada - Grand Hotel"
        cuerpo = (
            f"Hola {nombre_cliente},\n\n"
            f"Se ha generado exitosamente el pago y la factura de tu estadía/servicios.\n"
            f"Número de Factura: #{numero_factura}\n"
            f"Monto Total Pagado: ${monto:,.2f}\n\n"
            f"Puedes descargar el PDF desde tu portal.\n"
            f"¡Gracias por tu preferencia!"
        )
        return EmailService.send_email(correo, asunto, cuerpo)
