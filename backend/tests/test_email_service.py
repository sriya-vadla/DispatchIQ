
import logging
from unittest.mock import patch

import pytest

from apps.services import email_service


def test_email_not_sent_when_smtp_is_not_configured(monkeypatch, caplog):
    monkeypatch.delenv("SMTP_HOST", raising=False)

    with patch("apps.services.email_service.smtplib.SMTP") as smtp:
        with caplog.at_level(logging.WARNING):
            email_service.send_company_verification_email(
                "admin@example.com", "test-token"
            )

    smtp.assert_not_called()
    assert "SMTP is not configured" in caplog.text
    assert "test-token" not in caplog.text


def test_email_requires_sender_when_smtp_is_configured(monkeypatch):
    monkeypatch.setenv("SMTP_HOST", "smtp.example.com")
    monkeypatch.delenv("SMTP_USERNAME", raising=False)
    monkeypatch.delenv("SMTP_FROM_EMAIL", raising=False)

    with patch("apps.services.email_service.smtplib.SMTP") as smtp:
        with pytest.raises(RuntimeError, match="SMTP_FROM_EMAIL"):
            email_service.send_company_verification_email(
                "admin@example.com", "test-token"
            )

    smtp.assert_not_called()


def test_email_sends_with_tls_and_authentication(monkeypatch):
    monkeypatch.setenv("SMTP_HOST", "smtp.example.com")
    monkeypatch.setenv("SMTP_PORT", "2525")
    monkeypatch.setenv("SMTP_USERNAME", "sender@example.com")
    monkeypatch.setenv("SMTP_PASSWORD", "smtp-password")
    monkeypatch.delenv("SMTP_FROM_EMAIL", raising=False)
    monkeypatch.setenv("APP_PUBLIC_URL", "https://dispatchiq.example/")
    monkeypatch.delenv("SMTP_USE_TLS", raising=False)

    with patch("apps.services.email_service.smtplib.SMTP") as smtp:
        server = smtp.return_value.__enter__.return_value

        email_service.send_company_verification_email(
            "admin@example.com", "sample-token"
        )

    smtp.assert_called_once_with(
        "smtp.example.com", 2525, timeout=10
    )
    server.starttls.assert_called_once()
    server.login.assert_called_once_with(
        "sender@example.com", "smtp-password"
    )
    server.send_message.assert_called_once()

    message = server.send_message.call_args.args[0]
    assert message["To"] == "admin@example.com"
    assert message["From"] == "sender@example.com"
    assert message["Subject"] == "Verify your DispatchIQ company email"
    assert "https://dispatchiq.example/verify-company-email?token=sample-token" in message.get_content()


def test_email_sends_without_tls_or_authentication(monkeypatch):
    monkeypatch.setenv("SMTP_HOST", "smtp.example.com")
    monkeypatch.setenv("SMTP_USE_TLS", "false")
    monkeypatch.setenv("SMTP_FROM_EMAIL", "noreply@example.com")
    monkeypatch.delenv("SMTP_USERNAME", raising=False)
    monkeypatch.delenv("SMTP_PASSWORD", raising=False)
    monkeypatch.delenv("SMTP_PORT", raising=False)
    monkeypatch.delenv("APP_PUBLIC_URL", raising=False)

    with patch("apps.services.email_service.smtplib.SMTP") as smtp:
        server = smtp.return_value.__enter__.return_value

        email_service.send_company_verification_email(
            "admin@example.com", "another-token"
        )

    smtp.assert_called_once_with(
        "smtp.example.com", 587, timeout=10
    )
    server.starttls.assert_not_called()
    server.login.assert_not_called()
    server.send_message.assert_called_once()

    message = server.send_message.call_args.args[0]
    assert message["From"] == "noreply@example.com"
    assert "http://localhost:3000/verify-company-email?token=another-token" in message.get_content()
