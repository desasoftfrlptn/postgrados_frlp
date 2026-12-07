import logging
import smtplib
from datetime import datetime, timezone
from email.message import EmailMessage
from html import escape
from urllib.parse import quote

from src.core.config import settings
from src.shared.correo.cliente_smtp import enviar_mensaje_correo

logger = logging.getLogger(__name__)
_LOGO_UTN_URL = "https://www.frlp.utn.edu.ar/themes/custom/b5frlp/logo.svg"


def enviar_email_recuperacion_contrasena(
    destinatario: str,
    codigo: str,
    expira_en: datetime,
) -> None:
    fecha_expiracion = expira_en.astimezone(timezone.utc).strftime("%d/%m/%Y %H:%M UTC")
    enlace = (
        f"{settings.frontend_url}/restablecer-contrasena"
        f"?email={quote(destinatario, safe='')}&codigo={quote(codigo, safe='')}"
    )

    texto = (
        "Hola,\n\n"
        "Recibimos una solicitud para restablecer la contraseña de tu cuenta "
        "en el Sistema de Posgrado UTN FRLP.\n\n"
        f"Tu código de recuperación es: {codigo}\n"
        f"También podés restablecer tu contraseña directamente desde este enlace:\n"
        f"{enlace}\n\n"
        f"Este código es de un solo uso y vence el {fecha_expiracion} (30 minutos).\n"
        "Si no realizaste esta solicitud, podés ignorar este correo de forma segura.\n"
    )

    contenido_html = (
        "<p>Hola,</p>"
        "<p>Recibimos una solicitud para restablecer la contraseña de tu cuenta "
        "en el <strong>Sistema de Posgrado UTN FRLP</strong>.</p>"
        f'<p style="margin:20px 0"><a href="{escape(enlace)}" '
        'style="display:inline-block;padding:12px 20px;background:#2a3441;color:#fff;'
        'text-decoration:none;border-radius:6px;font-weight:bold">'
        "Restablecer contraseña</a></p>"
        "<p>O ingresá manualmente el siguiente código de un solo uso en la pantalla de recuperación:</p>"
        f'<p style="font-size:20px;letter-spacing:2px"><code><strong>{escape(codigo)}</strong></code></p>'
        f"<p style=\"color:#59636e;font-size:13px\">El código vence el {escape(fecha_expiracion)} (30 minutos). "
        "Si no solicitaste este cambio, podés ignorar este correo.</p>"
    )

    mensaje = EmailMessage()
    mensaje["Subject"] = "Recuperación de contraseña - Posgrado UTN FRLP"
    mensaje["From"] = settings.email_from or settings.smtp_user
    mensaje["To"] = destinatario
    mensaje.set_content(texto)
    mensaje.add_alternative(
        f"""\
        <!doctype html>
        <html lang="es">
          <body style="margin:0;background:#f3f5f7;color:#20242a;font-family:Arial,sans-serif">
            <table role="presentation" width="100%" cellspacing="0" cellpadding="0"
                   style="background:#f3f5f7;padding:24px 12px">
              <tr><td align="center">
                <table role="presentation" width="600" cellspacing="0" cellpadding="0"
                       style="max-width:600px;background:#fff;border-radius:8px">
                  <tr><td style="padding:24px 32px;border-bottom:1px solid #e3e7eb">
                    <img src="{_LOGO_UTN_URL}" alt="Logo UTN Facultad Regional La Plata"
                         width="180" style="display:block;max-width:100%;height:auto">
                  </td></tr>
                  <tr><td style="padding:24px 32px;line-height:1.6">
                    {contenido_html}
                  </td></tr>
                  <tr><td style="padding:16px 32px;color:#59636e;font-size:13px;
                                 border-top:1px solid #e3e7eb">
                    Posgrado · Universidad Tecnológica Nacional · Facultad Regional La Plata
                  </td></tr>
                </table>
              </td></tr>
            </table>
          </body>
        </html>
        """,
        subtype="html",
    )

    try:
        enviar_mensaje_correo(mensaje)
    except (OSError, smtplib.SMTPException):
        logger.exception("No se pudo enviar el correo de recuperación de contraseña")
