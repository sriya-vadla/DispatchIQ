"""Minimal SMTP adapter for transactional company-onboarding email."""

import logging
import os
import smtplib
from email.message import EmailMessage


logger = logging.getLogger(__name__)


def send_company_verification_email(recipient: str, token: str) -> None:
    """Send a verification link when SMTP is configured.

    The raw token is intentionally never logged.  Deployments without SMTP
    configured retain the pending registration and can use resend after SMTP
    configuration is completed.
    """
    smtp_host = os.getenv("SMTP_HOST")
    if not smtp_host:
        logger.warning("Company verification email not sent because SMTP is not configured.")
        return

    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SMTP_FROM_EMAIL", smtp_username)
    public_url = os.getenv("APP_PUBLIC_URL", "http://localhost:3000").rstrip("/")
    verification_url = f"{public_url}/verify-company-email?token={token}"

    if not sender:
        raise RuntimeError("SMTP_FROM_EMAIL or SMTP_USERNAME is required when SMTP is configured.")

    message = EmailMessage()
    message["Subject"] = "Verify your DispatchIQ company email"
    message["From"] = sender
    message["To"] = recipient
    message.set_content(
        "Verify your company email to continue DispatchIQ onboarding:\n\n"
        f"{verification_url}\n\n"
        "This link expires automatically."
    )

    with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as smtp:
        if os.getenv("SMTP_USE_TLS", "true").lower() == "true":
            smtp.starttls()
        if smtp_username and smtp_password:
            smtp.login(smtp_username, smtp_password)
        smtp.send_message(message)
