"""Optional email delivery. If the SMTP settings are missing, sending is skipped."""

from __future__ import annotations

import logging
import os
import smtplib
import ssl
from email.message import EmailMessage

log = logging.getLogger("mabonx")


def smtp_configured() -> bool:
    keys = ("SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_PASS", "MAIL_FROM")
    return all(os.environ.get(key) for key in keys)


def bcc_addresses() -> list[str]:
    """MAIL_BCC is optional and comma separated. Blank entries are ignored."""
    raw = os.environ.get("MAIL_BCC") or ""
    return [part.strip() for part in raw.split(",") if part.strip()]


def _safe_detail(exc: Exception, secret: str) -> str:
    """Short error text for the log, with the password removed and the length capped."""
    text = " ".join(str(exc).split())
    if secret:
        text = text.replace(secret, "***")
    return text[:200]


def send_report(to_addr: str, preferred: str, pdf: bytes) -> str:
    """Return sent, skipped, or failed. Never raises."""
    if not smtp_configured():
        return "skipped"
    host = os.environ["SMTP_HOST"]
    try:
        port = int(os.environ["SMTP_PORT"])
    except ValueError:
        log.error("email skipped: SMTP_PORT is not a number")
        return "failed"
    user = os.environ["SMTP_USER"]
    # Google shows app passwords in groups separated by spaces. Gmail wants them without.
    password = "".join(os.environ["SMTP_PASS"].split())
    sender = os.environ["MAIL_FROM"]
    message = EmailMessage()
    message["Subject"] = "Your Mabonx Cosmic Architecture report"
    message["From"] = sender
    message["To"] = to_addr
    hidden = bcc_addresses()
    if hidden:
        # SMTP.send_message delivers these and strips the header from the copy the customer receives.
        message["Bcc"] = ", ".join(hidden)
    message.set_content(
        f"Hi {preferred},\n\n"
        "Your Cosmic Architecture report is attached. It is a first look at your Human Design, "
        "your astrology, and your numerology, made for reflection and curiosity.\n\n"
        "Keep what feels true and leave the rest. This is a mirror for entertainment and "
        "self-discovery, not a prediction and not professional advice.\n\n"
        "You can always find Mabonx at https://mabonx.com\n\n"
        "With warmth,\n"
        "Mabonx\n"
    )
    safe = "".join(ch for ch in preferred if ch.isalnum())[:40] or "Report"
    message.add_attachment(
        pdf,
        maintype="application",
        subtype="pdf",
        filename=f"Mabonx-Cosmic-Architecture-{safe}.pdf",
    )
    stage = "connect"
    try:
        context = ssl.create_default_context()
        if port == 465:
            smtp = smtplib.SMTP_SSL(host, port, timeout=20, context=context)
        else:
            smtp = smtplib.SMTP(host, port, timeout=20)
        with smtp:
            stage = "ehlo"
            smtp.ehlo()
            if port != 465:
                stage = "starttls"
                smtp.starttls(context=context)
                stage = "ehlo after starttls"
                smtp.ehlo()
            stage = "login"
            smtp.login(user, password)
            stage = "send"
            smtp.send_message(message)
    except Exception as exc:
        log.error("email failed at %s: %s: %s", stage, type(exc).__name__, _safe_detail(exc, password))
        return "failed"
    return "sent"
