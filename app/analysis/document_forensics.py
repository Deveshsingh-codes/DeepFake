from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np


def analyze_document_consistency(path: Path, ocr_text: str) -> dict[str, object]:
    image = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if image is None:
        return {"available": False, "signals": [], "checks": [], "anomaly_score": None}
    height, width = image.shape
    edges = cv2.Canny(image, 80, 180)
    edge_density = float(np.count_nonzero(edges)) / float(max(1, width * height))
    checks = ["Checked image dimensions and grayscale edge distribution", "Checked OCR text presence against document-like image content"]
    signals = []
    values = []
    if width < 300 or height < 200:
        signals.append("Document image is unusually small for reliable OCR/layout review")
        values.append(0.55)
    if not ocr_text.strip():
        signals.append("No readable text was found for consistency analysis")
        values.append(0.45)
    if edge_density < 0.01:
        signals.append("Very low edge density may indicate a blank, blurred, or flattened document image")
        values.append(0.5)
    return {"available": True, "signals": signals, "checks": checks, "edge_density": round(edge_density, 5), "anomaly_score": round(float(np.mean(values)), 4) if values else 0.0, "limitations": ["No official template or government database comparison is performed."]}