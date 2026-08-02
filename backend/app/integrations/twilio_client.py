"""
Thin wrapper around Twilio's WhatsApp Sandbox API. When DEMO_MODE is true
(default), messages are logged instead of actually sent — so re-engagement
flows can be demoed end-to-end without a Twilio account.

To go live: set DEMO_MODE=false and fill in TWILIO_ACCOUNT_SID,
TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_FROM in your .env. Join the sandbox by
texting the join code (from your Twilio console) to the sandbox number from
the phone number you want to test with.
"""
from app.config import settings


class TwilioWhatsAppClient:
    def __init__(self):
        self.account_sid = settings.twilio_account_sid
        self.auth_token = settings.twilio_auth_token
        self.from_number = settings.twilio_whatsapp_from

    @property
    def is_configured(self) -> bool:
        return bool(self.account_sid and self.auth_token) and not settings.demo_mode

    def send_message(self, to_number: str, body: str) -> dict:
        if not self.is_configured:
            # Demo mode: pretend it sent successfully so the flow can be shown end-to-end.
            return {"status": "demo_sent", "to": to_number, "body": body}

        from twilio.rest import Client

        client = Client(self.account_sid, self.auth_token)
        message = client.messages.create(
            from_=self.from_number,
            to=f"whatsapp:{to_number}",
            body=body,
        )
        return {"status": message.status, "to": to_number, "body": body, "sid": message.sid}


twilio_client = TwilioWhatsAppClient()
