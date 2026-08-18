from __future__ import annotations

from pathlib import Path

from app.security.masking import mask_sensitive


def extract_text(path: Path) -> dict[str, object]:
    try:
        import pytesseract
        from PIL import Image
        text = pytesseract.image_to_string(Image.open(path))
        return {"available": True, "text": mask_sensitive(text), "raw_length": len(text)}
    except (ImportError, OSError, RuntimeError):
        return {"available": False, "text": "", "raw_length": 0, "message": "OCR engine unavailable. Install/configure OCR engine to enable text analysis."}