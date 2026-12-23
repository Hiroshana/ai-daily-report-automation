import logging
import smtplib
import ssl

from dataclasses import dataclass
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from time import perf_counter

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailServiceError(Exception):
    """Raised when an email service operation fails."""


@dataclass
class EmailResult:
    """Structured email submission result."""

    success: bool
    message_id: str
    duration_seconds: float


class EmailService:
    """Service responsible for sending email messages."""

    def __init__(self) -> None:
        self.smtp_server = settings.SMTP_SERVER
        self.smtp_port = settings.SMTP_PORT
        self.smtp_timeout = settings.SMTP_TIMEOUT

        self.sender_email = settings.SENDER_EMAIL
        self.sender_password = settings.SENDER_PASSWORD
        self.recipient_email = settings.RECIPIENT_EMAIL

        logger.info(
            "Email service initialised. Server: %s, Port: %d",
            self.smtp_server,
            self.smtp_port,
        )

    def _build_message(
        self,
        subject: str,
        body: str,
        html_body: str | None = None,
    ) -> EmailMessage:
        """Construct and validate an email message."""

        if not subject.strip():
            raise EmailServiceError("Email subject is required.")

        if "\r" in subject or "\n" in subject:
            raise EmailServiceError("Email subject must not contain line breaks.")

        if not body.strip():
            raise EmailServiceError("Email body is required.")

        try:
            message = EmailMessage()

            message["From"] = self.sender_email
            message["To"] = self.recipient_email
            message["Subject"] = subject.strip()
            message["Date"] = formatdate(localtime=True)
            message["Message-ID"] = make_msgid()

            message.set_content(body)

            if html_body:
                message.add_alternative(
                    html_body,
                    subtype="html",
                )

            return message

        except (ValueError, TypeError) as exc:
            logger.error(
                "Email construction failed. Error type: %s",
                type(exc).__name__,
            )

            raise EmailServiceError("Unable to construct email message.") from None

    def send(
        self,
        subject: str,
        body: str,
        html_body: str | None = None,
    ) -> EmailResult:
        """Send an email using SMTP with STARTTLS."""

        message = self._build_message(
            subject=subject,
            body=body,
            html_body=html_body,
        )

        logger.info("Email submission started.")

        start_time = perf_counter()

        try:
            ssl_context = ssl.create_default_context()

            with smtplib.SMTP(
                host=self.smtp_server,
                port=self.smtp_port,
                timeout=self.smtp_timeout,
            ) as server:

                server.ehlo()

                server.starttls(context=ssl_context)

                server.ehlo()

                server.login(
                    self.sender_email,
                    self.sender_password.get_secret_value(),
                )

                refused = server.send_message(
                    message,
                    from_addr=self.sender_email,
                    to_addrs=[self.recipient_email],
                )

                if refused:
                    raise EmailServiceError("SMTP server refused the recipient.")

            duration = perf_counter() - start_time

            result = EmailResult(
                success=True,
                message_id=str(message["Message-ID"]),
                duration_seconds=round(duration, 2),
            )

            logger.info(
                "Email accepted by SMTP server. " "Duration: %.2f seconds",
                result.duration_seconds,
            )

            return result

        except smtplib.SMTPAuthenticationError:
            logger.error("SMTP authentication failed.")

            raise EmailServiceError("Email authentication failed.") from None

        except smtplib.SMTPRecipientsRefused:
            logger.error("SMTP recipient refused.")

            raise EmailServiceError("SMTP server refused the recipient.") from None

        except TimeoutError:
            logger.error("SMTP connection timed out.")

            raise EmailServiceError("Email operation timed out.") from None

        except ssl.SSLError:
            logger.error("SMTP TLS operation failed.")

            raise EmailServiceError(
                "Unable to establish a secure SMTP connection."
            ) from None

        except (smtplib.SMTPException, OSError) as exc:
            logger.error(
                "Email submission failed. Error type: %s",
                type(exc).__name__,
            )

            raise EmailServiceError("Unable to send email.") from None
