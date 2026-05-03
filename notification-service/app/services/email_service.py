import logging
from ..config import settings

logger = logging.getLogger(__name__)


class EmailService:
    async def send(self, to_email: str, subject: str, body: str) -> bool:
        """
        Send an email via SMTP.
        In production, replace with real SMTP logic using aiosmtplib.
        For now, logs the email content for development/testing.
        """
        try:
            logger.info(
                "EMAIL [to=%s] [subject=%s]\n%s",
                to_email,
                subject,
                body,
            )
            # Example real implementation using aiosmtplib:
            # import aiosmtplib
            # from email.mime.text import MIMEText
            # msg = MIMEText(body, "html")
            # msg["Subject"] = subject
            # msg["From"] = f"{settings.smtp_from_name} <{settings.smtp_user}>"
            # msg["To"] = to_email
            # await aiosmtplib.send(
            #     msg,
            #     hostname=settings.smtp_host,
            #     port=settings.smtp_port,
            #     username=settings.smtp_user,
            #     password=settings.smtp_password,
            #     start_tls=True,
            # )
            return True
        except Exception as e:
            logger.error("Failed to send email to %s: %s", to_email, str(e))
            return False
