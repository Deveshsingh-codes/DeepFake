from __future__ import annotations

import re

_AADHAAR = re.compile(r"(?<!\d)(\d[ -]?){12}(?!\d)")
_PAN = re.compile(r"\b([A-Z]{5})(\d{4})([A-Z])\b", re.I)
_PHONE = re.compile(r"(?<!\d)(?:\+?\d[\d ()-]{8,}\d)(?!\d)")
_EMAIL = re.compile(r"\b([\w.+-])[\w.+-]*(@[\w.-]+\.[A-Za-z]{2,})\b")


def mask_sensitive(text: str) -> str:
    masked = _AADHAAR.sub(lambda match: "XXXX XXXX " + re.sub(r"\D", "", match.group())[-4:] + " ", text)
    masked = _PAN.sub(lambda match: match.group(1)[:3] + "****" + match.group(3), masked.upper())
    masked = _PHONE.sub("[PHONE REDACTED]", masked)
    return _EMAIL.sub(r"\1***\2", masked)