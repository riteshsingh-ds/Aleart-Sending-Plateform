from app.config import settings

def send_push(token: str, title: str, body: str) -> tuple[str, str]:
    if not settings.firebase_credentials:
        return "not_configured", "Firebase credentials not configured"
    try:
        import firebase_admin
        from firebase_admin import credentials, messaging
        if not firebase_admin._apps:
            firebase_admin.initialize_app(credentials.Certificate(settings.firebase_credentials))
        msg = messaging.Message(
            notification=messaging.Notification(title=title, body=body),
            android=messaging.AndroidConfig(priority="high"),
            token=token
        )
        result = messaging.send(msg)
        return "provider_accepted", result
    except Exception as exc:
        return "failed", str(exc)[:500]

def send_sms(phone: str, body: str) -> tuple[str, str]:
    if not (settings.twilio_account_sid and settings.twilio_auth_token and settings.twilio_from_number):
        return "not_configured", "Twilio SMS credentials not configured"
    try:
        from twilio.rest import Client
        msg = Client(settings.twilio_account_sid, settings.twilio_auth_token).messages.create(
            to=phone, from_=settings.twilio_from_number, body=body[:1500]
        )
        return "provider_accepted", msg.sid
    except Exception as exc:
        return "failed", str(exc)[:500]

def place_call(phone: str, incident_id: int) -> tuple[str, str]:
    if not (settings.twilio_account_sid and settings.twilio_auth_token and settings.twilio_from_number):
        return "not_configured", "Twilio voice credentials not configured"
    try:
        from twilio.rest import Client
        callback = f"{settings.public_base_url}/voice/incident/{incident_id}"
        call = Client(settings.twilio_account_sid, settings.twilio_auth_token).calls.create(
            to=phone, from_=settings.twilio_from_number, url=callback
        )
        return "provider_accepted", call.sid
    except Exception as exc:
        return "failed", str(exc)[:500]
