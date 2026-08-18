from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import ExifTags, Image


def analyze_metadata(path: Path) -> dict[str, Any]:
    result: dict[str, Any] = {"available": False, "tags": {}, "anomalies": []}
    try:
        with Image.open(path) as image:
            result["available"] = True
            exif = image.getexif()
            tags = {ExifTags.TAGS.get(key, str(key)): str(value)[:160] for key, value in exif.items()}
            result["tags"] = tags
            if tags.get("Software"):
                result["anomalies"].append(f"Editing software metadata present: {tags['Software']}")
    except (OSError, ValueError):
        result["anomalies"].append("Metadata could not be read")
    return result