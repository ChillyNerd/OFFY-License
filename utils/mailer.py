import logging
import os
import smtplib
from email.message import EmailMessage

from utils.config import Config
from typing import List

class Mailer:
    def __init__(self, config: Config, app_password: str = os.environ.get('APP_PASSWORD')):
        self.log = logging.getLogger("MAILER")
        self.app_password = app_password
        self.code_ttl = config.code_ttl
        self.mailer_login = config.mailer_login
        self.mail_server = config.mailer_server

    def send_message(self, to_: List[str], subject: str, content: str):
        msg = EmailMessage()
        app_password = self.app_password
        msg["From"] = self.mailer_login
        msg["To"] = "; ".join(to_)
        msg["Subject"] = subject
        msg.set_content(content)

        with smtplib.SMTP_SSL(self.mail_server, 465) as smtp:
            smtp.login(self.mailer_login, app_password)
            smtp.send_message(msg)