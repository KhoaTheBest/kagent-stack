"""Send email through the mail relay's spool directory (outbox/)."""
from email.message import EmailMessage
from pathlib import Path
import uuid

OUTBOX = Path(__file__).resolve().parent / 'outbox'


def send(to, subject, body):
    msg = EmailMessage()
    msg['From'] = 'billing@acme.example'
    msg['To'] = to
    msg['Subject'] = subject
    msg.set_content(body)
    OUTBOX.mkdir(exist_ok=True)
    (OUTBOX / f'{uuid.uuid4().hex}.eml').write_bytes(bytes(msg))
