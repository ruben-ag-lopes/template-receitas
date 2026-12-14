"""Envio da receita por email (SMTP da biblioteca padrao, sem servicos pagos).

Por omissao usa o Gmail: SMTP_USER e SMTP_PASSWORD (uma "palavra-passe de
aplicacao", nao a da conta) vem de variaveis de ambiente, nunca do codigo.
"""

import mimetypes
import os
import re
import smtplib
from email.message import EmailMessage
from pathlib import Path

# um so destinatario: sem espacos, virgulas ou mudancas de linha
_ADDRESS_RE = re.compile(r"[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+")


class DeliveryError(RuntimeError):
    pass


def is_address(text: str) -> bool:
    return bool(_ADDRESS_RE.fullmatch(text))


def email_configured() -> bool:
    return bool(os.environ.get("SMTP_USER") and os.environ.get("SMTP_PASSWORD"))


def send_file(to: str, subject: str, path: Path) -> None:
    if not email_configured():
        raise DeliveryError("O envio por email nao esta configurado (ver lancar.md).")
    if not is_address(to):
        raise DeliveryError("Endereco de email invalido.")

    user = os.environ["SMTP_USER"]
    message = EmailMessage()
    message["From"] = user
    message["To"] = to
    message["Subject"] = " ".join(subject.split())
    message.set_content("Segue em anexo a tua receita.")
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    maintype, subtype = mime.split("/", 1)
    message.add_attachment(path.read_bytes(), maintype=maintype, subtype=subtype, filename=path.name)

    host = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    try:
        with smtplib.SMTP_SSL(host, int(os.environ.get("SMTP_PORT", "465")), timeout=30) as smtp:
            smtp.login(user, os.environ["SMTP_PASSWORD"])
            smtp.send_message(message)
    except smtplib.SMTPAuthenticationError as exc:
        raise DeliveryError("O servidor de email recusou o utilizador ou a palavra-passe.") from exc
    except (smtplib.SMTPException, OSError) as exc:
        raise DeliveryError(f"Falhou o envio do email: {exc}") from exc
