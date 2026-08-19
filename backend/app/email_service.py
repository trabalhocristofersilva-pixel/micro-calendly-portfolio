from .config import settings

def send_confirmation(guest_name: str, guest_email: str, start_at):
    if not settings.resend_api_key or not settings.email_from:
        return {"mode": "demo", "message": "Confirmação simulada — nenhuma chave de e-mail foi configurada."}
    try:
        import resend
        resend.api_key = settings.resend_api_key
        resend.Emails.send({
            "from": settings.email_from,
            "to": [guest_email],
            "subject": "Agendamento confirmado",
            "html": f"<p>Olá {guest_name}, seu agendamento foi confirmado para {start_at}.</p>",
        })
        return {"mode": "resend", "message": "E-mail enviado."}
    except Exception:
        return {"mode": "demo", "message": "Não foi possível enviar o e-mail; confirmação mantida no sistema."}
