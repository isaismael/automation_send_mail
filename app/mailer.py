import os
import smtplib
from email.message import EmailMessage
from email.utils import make_msgid
from html import escape
from pathlib import Path
from string import Template

from dotenv import load_dotenv

load_dotenv()

SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
MAIL_FROM = os.getenv("MAIL_FROM", SMTP_USER)
LOGIN_URL = os.getenv("LOGIN_URL", "")

SUBJECT = "¡Migramos a una nueva página!"

TEMPLATES_DIR = Path(__file__).parent / "templates"

# Se usa string.Template ($variable) y no f-strings porque el HTML tiene llaves
HTML_TEMPLATE = Template((TEMPLATES_DIR / "migration_mail.html").read_text(encoding="utf-8"))

# Logo de la navbar de la web, embebido en el mail (no depende de que la web este online)
LOGO_BYTES = (TEMPLATES_DIR / "logo.png").read_bytes()


def open_smtp() -> smtplib.SMTP:
    smtp = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
    smtp.starttls()
    smtp.login(SMTP_USER, SMTP_PASSWORD)
    return smtp


def build_text(to: str, password: str) -> str:
    # Version en texto plano, para clientes de correo que no muestran HTML
    return f"""¡Hola!

En Cine Las Tipas renovamos nuestros sistemas y estrenamos una nueva página web,
pensada para que comprar tus entradas y tu candy sea más fácil que nunca.

Sos parte de nuestra comunidad y queremos seguir en contacto con vos. Por eso ya
pasamos tu cuenta a la nueva plataforma: no tenés que registrarte de nuevo,
solo ingresar con estos datos:

  Mail: {to}
  Contraseña: {password}

Ingresá en: {LOGIN_URL}

- Por seguridad, te recomendamos cambiar la contraseña después de iniciar sesión.
- Actualizá tu información personal en el panel de tu cuenta.

Gracias por seguir eligiéndonos. ¡Te esperamos en la sala!

Este mail se envió automáticamente, no lo respondas.
"""


def build_html(to: str, password: str, logo_cid: str) -> str:
    # escape() evita que un mail o contraseña con < > & rompa el HTML
    return HTML_TEMPLATE.substitute(
        logo_cid=logo_cid,
        email=escape(to),
        password=escape(password),
        login_url=escape(LOGIN_URL),
    )


def build_message(to: str, password: str) -> EmailMessage:
    msg = EmailMessage()
    msg["Subject"] = SUBJECT
    msg["From"] = MAIL_FROM
    msg["To"] = to
    msg.set_content(build_text(to, password))

    # El cid une la etiqueta <img src="cid:..."> con la imagen adjunta
    logo_cid = make_msgid(domain="lastipascinemas.com.ar")
    msg.add_alternative(build_html(to, password, logo_cid[1:-1]), subtype="html")
    msg.get_payload()[1].add_related(LOGO_BYTES, maintype="image", subtype="png", cid=logo_cid)
    return msg
