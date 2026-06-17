import resend
from config.settings import RESEND_API_KEY, EMAIL_TO, EMAIL_FROM


def send_email(html_content: str, subject: str = "🍒 Cherry AI Daily Digest") -> bool:
    """
    Send email via Resend API.
    Free tier: 3,000 emails/month, no SMTP needed.
    """
    if not RESEND_API_KEY:
        print("[Email] No Resend API key. Skipping.")
        return False

    resend.api_key = RESEND_API_KEY

    try:
        params = {
            "from": EMAIL_FROM,
            "to": [EMAIL_TO],
            "subject": subject,
            "html": html_content,
        }
        result = resend.Emails.send(params)
        print(f"[Email] Sent successfully. ID: {result.get('id', 'ok')}")
        return True
    except Exception as e:
        print(f"[Email] Failed: {e}")
        return False