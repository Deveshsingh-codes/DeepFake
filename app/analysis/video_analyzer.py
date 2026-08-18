from __future__ import annotations

import uuid
from pathlib import Path

import cv2
import numpy as np

from app.analysis.result import AnalysisResult
from app.analysis.forensic_analyzer import analyze_frame_forensics
from app.analysis.face_analyzer import detect_face_boxes
from app.analysis.risk_engine import assess
from app.models.image_model import ImageModel
from app.utils.file_utils import VIDEO_EXTENSIONS, sha256_file, validate_media


def analyze_video(path: str | Path, model_directory: str | Path, sample_rate: float = 1.0, max_frames: int = 120, progress=None, cancel_event=None) -> AnalysisResult:
    video_path = validate_media(path, VIDEO_EXTENSIONS)
    capture = cv2.VideoCapture(str(video_path))
    if not capture.isOpened():
        raise ValueError("Video codec is unavailable or the video is corrupt")
    fps = capture.get(cv2.CAP_PROP_FPS) or 0.0
    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    resolution = [int(capture.get(cv2.CAP_PROP_FRAME_WIDTH)), int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))]
    duration = frame_count / fps if fps else 0.0
    interval = max(1, round(fps / max(sample_rate, 0.1)))
    frames = 0
    faces = 0
    timeline = []
    anomaly_values = []
    model_scores = []
    model = ImageModel(model_directory)
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml") if hasattr(cv2, "CascadeClassifier") else None
    while frames < max_frames:
        if cancel_event is not None and cancel_event.is_set():
            break
        ok, frame = capture.read()
        if not ok:
            break
        index = int(capture.get(cv2.CAP_PROP_POS_FRAMES)) - 1
        if index % interval:
            continue
        frames += 1
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        count = len(cascade.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))) if cascade is not None else 0
        faces += count
        boxes = detect_face_boxes(gray)
        inference_frame = frame
        if boxes:
            x, y, width, height = max(boxes, key=lambda box: box[2] * box[3])
            inference_frame = frame[y:y + height, x:x + width]
        model_score = model.predict_array(inference_frame)
        if model_score is not None:
            model_scores.append(model_score)
        forensic = analyze_frame_forensics(frame)
        anomaly = forensic["anomaly_score"]
        anomaly_values.append(anomaly)
        timeline.append({"time": round(index / fps, 2) if fps else 0, "faces": count, "anomaly_score": anomaly, "model_score": model_score})
        if progress:
            progress(min(99, round(frames / max_frames * 100)), frames, max_frames)
    capture.release()
    frame_score = float(np.mean(anomaly_values)) if anomaly_values else None
    model_score = float(np.mean(model_scores)) if model_scores else None
    score, level, signals = assess([("Sampled-frame forensic anomaly", frame_score), ("AI deepfake model signal", model_score)], minimum_evidence=1)
    assessment = "INCONCLUSIVE" if model_score is None or score is None else "LIKELY AUTHENTIC" if score < 25 else "SUSPICIOUS" if score < 50 else "LIKELY MANIPULATED"
    limitations = ["Frame-level forensic analysis is heuristic and may miss temporal manipulation.", "Forensic screening only - not legal or official verification."]
    if model_score is None:
        limitations.append("AI deepfake model unavailable; video result uses forensic evidence only.")
    return AnalysisResult(str(uuid.uuid4()), sha256_file(video_path), "video", "video", assessment, score, level, model.status, signals, {"duration_seconds": round(duration, 2), "fps": round(fps, 3), "resolution": resolution, "frame_count": frame_count, "frames_analyzed": frames, "faces_detected": faces, "model_frames": len(model_scores), "model_score": model_score, "timeline": timeline}, limitations)