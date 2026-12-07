import argparse
import smtplib
from email.message import EmailMessage

from src.core.config import settings
from src.shared.correo.cliente_smtp import enviar_mensaje_correo


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Envía un correo de prueba usando la configuración SMTP activa (.env)."
    )
    parser.add_argument(
        "--destinatario",
        required=True,
        help="Dirección de correo de destino para verificar la entrega real.",
    )
    args = parser.parse_args()

    mensaje = EmailMessage()
    mensaje["Subject"] = "Prueba de correo SMTP — Posgrado UTN FRLP"
    mensaje["From"] = settings.email_from or settings.smtp_user
    mensaje["To"] = args.destinatario.strip()
    mensaje.set_content(
        "Este es un correo de prueba enviado desde el Sistema de Posgrado UTN FRLP.\n"
        f"Servidor SMTP: {settings.smtp_host}:{settings.smtp_port}\n"
        f"STARTTLS: {settings.smtp_starttls} | SSL: {settings.smtp_use_ssl}\n"
    )

    try:
        enviar_mensaje_correo(mensaje)
    except (OSError, smtplib.SMTPException) as exc:
        raise SystemExit(
            f"Error al enviar correo via {settings.smtp_host}:{settings.smtp_port} "
            f"(STARTTLS={settings.smtp_starttls}, SSL={settings.smtp_use_ssl}): {exc}"
        ) from exc

    print(
        f"Correo de prueba enviado correctamente a {mensaje['To']} "
        f"via {settings.smtp_host}:{settings.smtp_port}."
    )


if __name__ == "__main__":
    main()
