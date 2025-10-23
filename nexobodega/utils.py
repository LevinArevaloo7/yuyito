import hashlib, secrets
from email.message import EmailMessage
import smtplib

def sha256(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def generar_codigo_verificacion():
    return secrets.token_hex(3).upper()

def enviar_email_smtp(smtp_conf: dict, destino: str, asunto: str, cuerpo: str) -> bool:
    if not smtp_conf.get('enabled'):
        return False
    try:
        msg = EmailMessage()
        msg['Subject'] = asunto
        msg['From'] = smtp_conf.get('from_addr')
        msg['To'] = destino
        msg.set_content(cuerpo)
        with smtplib.SMTP(smtp_conf.get('host'), smtp_conf.get('port')) as s:
            s.starttls()
            s.login(smtp_conf.get('user'), smtp_conf.get('password'))
            s.send_message(msg)
        return True
    except Exception as e:
        print('enviar_email_smtp error:', e)
        return False