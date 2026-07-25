"""
email_service.py
Sends the post-submission confirmation email. If SMTP credentials are
present in the environment, it sends for real (with the generated
document attached). If not, it "simulates" the send by writing the
exact email that would have gone out to sent_emails/, so the workflow
is fully demonstrable without needing real credentials.
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
EMAILS_DIR = BASE_DIR / "sent_emails"
EMAILS_DIR.mkdir(exist_ok=True)


def _build_email(data: dict, submission_id: int) -> tuple[str, str]:
    subject = f"CorpValet - Intake Confirmation #{submission_id:05d}"
    body = f"""Hi {data['full_name']},

Thanks for submitting your business formation intake to CorpValet.

Submission summary
-------------------
Business Name:              {data['business_name']}
Entity Type:                 {data['entity_type']}
State of Formation:          {data['state_of_formation']}
Registered Agent Required:   {data['registered_agent_required']}

Your reference number is #{submission_id:05d}. A confirmation document
is attached for your records.

Our team will follow up within 1-2 business days to continue your
formation process.

- CorpValet
"""
    return subject, body


def send_confirmation_email(data: dict, submission_id: int, attachment_path: Path | None) -> dict:
    """
    Returns a status dict:
      {"sent": bool, "simulated": bool, "path": str | None, "error": str | None}
    """
    subject, body = _build_email(data, submission_id)

    smtp_host = os.environ.get("SMTP_HOST")
    smtp_port = os.environ.get("SMTP_PORT")
    smtp_user = os.environ.get("SMTP_USER")
    smtp_password = os.environ.get("SMTP_PASSWORD")
    from_email = os.environ.get("FROM_EMAIL", smtp_user or "no-reply@corpvalet.example")

    smtp_configured = all([smtp_host, smtp_port, smtp_user, smtp_password])

    if not smtp_configured:
        return _simulate(data, submission_id, subject, body, from_email, reason=None)

    try:
        msg = MIMEMultipart()
        msg["From"] = from_email
        msg["To"] = data["email"]
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        if attachment_path and Path(attachment_path).exists():
            with open(attachment_path, "rb") as f:
                part = MIMEApplication(f.read(), Name=Path(attachment_path).name)
            part["Content-Disposition"] = f'attachment; filename="{Path(attachment_path).name}"'
            msg.attach(part)

        with smtplib.SMTP(smtp_host, int(smtp_port), timeout=10) as server:
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.sendmail(from_email, data["email"], msg.as_string())

        return {"sent": True, "simulated": False, "path": None, "error": None}

    except Exception as exc:  # noqa: BLE001 - deliberately broad: any SMTP failure should fall back
        return _simulate(data, submission_id, subject, body, from_email, reason=str(exc))


def _simulate(data, submission_id, subject, body, from_email, reason) -> dict:
    eml_path = EMAILS_DIR / f"email_{submission_id}.txt"
    header = ""
    if reason:
        header = f"[Live send failed, falling back to simulation: {reason}]\n\n"
    with open(eml_path, "w") as f:
        f.write(
            f"{header}To: {data['email']}\nFrom: {from_email}\nSubject: {subject}\n\n{body}\n"
        )
    return {"sent": False, "simulated": True, "path": str(eml_path), "error": reason}
