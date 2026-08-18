from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2
import numpy as np


def analyze_forensics(path: Path) -> dict[str, Any]:
    image = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("The image could not be decoded")
    result = analyze_frame_forensics(image)
    result["available"] = True
    return result


def analyze_frame_forensics(image: np.ndarray) -> dict[str, Any]:
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    detail = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    noise = float(np.std(gray.astype(np.float32) - cv2.GaussianBlur(gray, (3, 3), 0)))
    signals = []
    if detail < 12:
        signals.append("Image has unusually low local detail")
    if noise < 1.5:
        signals.append("Noise residual is unusually uniform")
    detail_anomaly = 1.0 if detail < 12 else max(0.0, min(1.0, (35 - detail) / 35))
    noise_anomaly = 1.0 if noise < 1.5 else max(0.0, min(1.0, (4 - noise) / 4))
    return {"signals": signals, "laplacian_variance": round(detail, 3), "noise_std": round(noise, 3), "anomaly_score": round((detail_anomaly + noise_anomaly) / 2, 4)}