from __future__ import annotations

import hashlib
from pathlib import Path

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_media(path: str | Path, allowed: set[str] | None = None, max_bytes: int = 512 * 1024 * 1024) -> Path:
    candidate = Path(path).expanduser().resolve()
    if not candidate.is_file():
        raise FileNotFoundError(f"File not found: {candidate}")
    if allowed and candidate.suffix.lower() not in allowed:
        raise ValueError(f"Unsupported file type: {candidate.suffix}")
    if candidate.stat().st_size > max_bytes:
        raise ValueError("File exceeds the 512 MB safety limit")
    return candidate