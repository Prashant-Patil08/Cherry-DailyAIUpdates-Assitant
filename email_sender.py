import smtplib

from email.mime.text import MIMEText

from config.settings import (
    EMAIL_USER,
    EMAIL_PASSWORD,
    EMAIL_TO
)

def send_email(content):

    msg = MIMEText(
        content,
        "plain",
        "utf-8"
    )

    msg["Subject"] = (
        "Cherry Daily AI Digest"
    )

    msg["From"] = EMAIL_USER

    msg["To"] = EMAIL_TO

    with smtplib.SMTP(
        "smtp.gmail.com",
        587
    ) as server:

        server.starttls()

        server.login(
            EMAIL_USER,
            EMAIL_PASSWORD
        )

        server.send_message(msg)

    print(
        "Daily digest sent."
    )