from pathlib import Path

import pytest

from app.analysis.image_analyzer import analyze_image
from app.analysis.video_analyzer import analyze_video
from app.config import MODEL_DIR
from app.models.model_manager import ModelManager


MODEL_READY = ModelManager(MODEL_DIR).status()["status"] == "available"
IMAGE = Path("data/samples/normal_image.png")
VIDEO = Path("data/samples/synthetic_video.mp4")


@pytest.mark.skipif(not MODEL_READY, reason="verified local deepfake model is not installed")
def test_real_model_image_inference():
    result = analyze_image(IMAGE, MODEL_DIR)
    assert result.evidence["model_score"] is not None
    assert 0.0 <= result.evidence["model_score"] <= 1.0
    assert result.model_status.startswith("AI deepfake model available")


@pytest.mark.skipif(not MODEL_READY or not VIDEO.is_file(), reason="verified model or synthetic video is unavailable")
def test_real_model_video_inference():
    result = analyze_video(VIDEO, MODEL_DIR, sample_rate=2.0, max_frames=4)
    assert result.evidence["frames_analyzed"] > 0
    assert result.evidence["model_frames"] == result.evidence["frames_analyzed"]
    assert result.evidence["model_score"] is not None


def test_image_without_model_is_inconclusive(tmp_path):
    result = analyze_image(IMAGE, tmp_path / "missing-model")
    assert result.assessment == "INCONCLUSIVE"
    assert result.evidence["forensics"]["available"] is True
    assert result.evidence["model_score"] is None