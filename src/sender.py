import smtplib
from datetime import date
from email.message import EmailMessage

from config import EMAIL_PASSWORD, EMAIL_RECEIVER, EMAIL_SENDER, SMTP_HOST, SMTP_PORT


def newsletter(body: str) -> None:
    today = date.today().strftime("%m/%d/%Y")
    msg = EmailMessage()
    msg["Subject"] = f"PubMed Weekly Digest - {today}"
    msg["From"] = EMAIL_SENDER
    msg["To"] = EMAIL_SENDER
    msg["Bcc"] = EMAIL_RECEIVER
    msg.set_content(body)
    with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT) as server:
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.send_message(msg)
