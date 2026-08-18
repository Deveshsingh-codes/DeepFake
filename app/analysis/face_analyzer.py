from __future__ import annotations

from pathlib import Path

import cv2


def detect_faces(path: Path) -> int:
    return len(detect_face_boxes(path))


def detect_face_boxes(source) -> list[tuple[int, int, int, int]]:
    if not hasattr(cv2, "CascadeClassifier"):
        return []
    image = cv2.imread(str(source), cv2.IMREAD_GRAYSCALE) if isinstance(source, Path) else source
    if image is None:
        return []
    detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    return [tuple(int(value) for value in box) for box in detector.detectMultiScale(image, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))]