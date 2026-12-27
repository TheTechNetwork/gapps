from email.message import EmailMessage
from threading import Thread
from flask import current_app
import smtplib
import ssl


def deliver(app, msg):
    """Returns True if the mail server accepted the message"""
    config = app.config
    try:
        with smtplib.SMTP(config["MAIL_SERVER"], config["MAIL_PORT"], timeout=30) as s:
            s.set_debuglevel(int(config["MAIL_DEBUG"]))
            if config["MAIL_USE_TLS"]:
                s.starttls(context=ssl.create_default_context())
            if config["MAIL_USERNAME"] and config["MAIL_PASSWORD"]:
                s.login(config["MAIL_USERNAME"], config["MAIL_PASSWORD"])
            s.send_message(msg)
    except (smtplib.SMTPException, OSError) as e:
        app.logger.error(f"Failed to send email: {e}")
        return False
    app.logger.debug("Email sent successfully")
    return True


def send_email(subject, recipients, text_body, html_body, async_send=True):
    sender = current_app.config["MAIL_DEFAULT_SENDER"]
    if not sender:
        current_app.logger.warning("MAIL_DEFAULT_SENDER not set - using MAIL_USERNAME")
        sender = current_app.config["MAIL_USERNAME"]

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = ", ".join(recipients)
    msg.set_content(text_body)
    msg.add_alternative(html_body, subtype="html")

    app = current_app._get_current_object()
    if not async_send:
        return deliver(app, msg)
    Thread(target=deliver, args=(app, msg)).start()
