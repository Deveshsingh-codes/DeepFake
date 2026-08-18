from __future__ import annotations

import uuid
from pathlib import Path

from PIL import Image

from app.analysis.face_analyzer import detect_faces
from app.analysis.forensic_analyzer import analyze_forensics
from app.analysis.metadata_analyzer import analyze_metadata
from app.analysis.result import AnalysisResult
from app.analysis.risk_engine import assess
from app.models.image_model import ImageModel
from app.utils.file_utils import IMAGE_EXTENSIONS, sha256_file, validate_media


def analyze_image(path: str | Path, model_directory: str | Path) -> AnalysisResult:
    file_path = validate_media(path, IMAGE_EXTENSIONS)
    with Image.open(file_path) as image:
        width, height = image.size
        image_format = image.format or file_path.suffix.upper().lstrip(".")
    metadata = analyze_metadata(file_path)
    forensic = analyze_forensics(file_path)
    faces = detect_faces(file_path)
    model = ImageModel(model_directory)
    model_score = model.predict(file_path)
    score, level, signals = assess([
        ("Editing software metadata detected", 0.75 if metadata["anomalies"] else 0.0),
        ("Forensic noise/detail anomaly", 0.55 if forensic["signals"] else 0.0),
        ("AI deepfake model signal", model_score),
    ])
    signals.extend(forensic["signals"])
    assessment = "INCONCLUSIVE" if model_score is None or score is None else "LIKELY AUTHENTIC" if score < 25 else "SUSPICIOUS" if score < 50 else "LIKELY MANIPULATED"
    limitations = ["Face detection is not identity verification."]
    if model_score is None:
        limitations.append("AI deepfake model unavailable or produced no compatible output; forensic evidence only.")
    return AnalysisResult(str(uuid.uuid4()), sha256_file(file_path), "image", "image", assessment, score, level, model.status, signals, {"dimensions": [width, height], "format": image_format, "size_bytes": file_path.stat().st_size, "metadata": metadata, "forensics": forensic, "face_count": faces, "model_score": model_score}, limitations)