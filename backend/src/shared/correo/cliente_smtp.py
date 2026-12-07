import smtplib
import ssl
from email.message import EmailMessage

from src.core.config import settings


def enviar_mensaje_correo(mensaje: EmailMessage) -> None:
    if not mensaje.get("From"):
        mensaje["From"] = settings.email_from or settings.smtp_user

    if settings.smtp_use_ssl:
        contexto_tls = ssl.create_default_context()
        with smtplib.SMTP_SSL(
            settings.smtp_host,
            settings.smtp_port,
            timeout=settings.smtp_timeout,
            context=contexto_tls,
        ) as servidor:
            if settings.smtp_user:
                servidor.login(settings.smtp_user, settings.smtp_password)
            servidor.send_message(mensaje)
        return

    with smtplib.SMTP(
        settings.smtp_host,
        settings.smtp_port,
        timeout=settings.smtp_timeout,
    ) as servidor:
        if settings.smtp_starttls:
            servidor.starttls(context=ssl.create_default_context())
        if settings.smtp_user:
            servidor.login(settings.smtp_user, settings.smtp_password)
        servidor.send_message(mensaje)
