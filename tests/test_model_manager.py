import hashlib
import json

import numpy as np

from app.models.image_model import ImageModel
from app.models.model_manager import ModelManager


def write_manifest(directory, model_bytes=b"valid model bytes"):
    model_path = directory / "model.onnx"
    model_path.write_bytes(model_bytes)
    digest = hashlib.sha256(model_bytes).hexdigest()
    (directory / "model.json").write_text(json.dumps({
        "model_file": "model.onnx",
        "download_url": "https://example.invalid/model.onnx",
        "sha256": digest,
        "input_size": [224, 224],
        "mean": [0.5, 0.5, 0.5],
        "std": [0.5, 0.5, 0.5],
        "fake_label_index": 1,
        "labels": ["Real", "Fake"],
        "license": "test",
    }), encoding="utf-8")


def test_missing_model_is_unavailable(tmp_path):
    status = ModelManager(tmp_path).status()
    assert status["status"] == "unavailable"
    assert "AI deepfake model unavailable" in status["detail"]


def test_invalid_model_checksum_is_rejected(tmp_path):
    write_manifest(tmp_path)
    (tmp_path / "model.onnx").write_bytes(b"changed")
    valid, detail = ModelManager(tmp_path).validate()
    assert not valid
    assert "checksum mismatch" in detail


def test_preprocessing_uses_model_contract(tmp_path):
    write_manifest(tmp_path)
    model = ImageModel(tmp_path)
    tensor = model.preprocess(np.zeros((20, 30, 3), dtype=np.uint8))
    assert tensor.shape == (1, 3, 224, 224)
    assert tensor.dtype == np.float32
    assert float(tensor.mean()) == -1.0


def test_inference_interface_maps_fake_logit(monkeypatch, tmp_path):
    write_manifest(tmp_path)

    class Input:
        name = "pixel_values"

    class Session:
        def get_inputs(self):
            return [Input()]

        def run(self, _, __):
            return [np.asarray([[0.0, 2.0]], dtype=np.float32)]

    manager = ModelManager(tmp_path)
    monkeypatch.setattr(manager, "load_image_model", lambda: Session())
    model = ImageModel(tmp_path, manager)
    score = model.predict_array(np.zeros((30, 30, 3), dtype=np.uint8))
    assert score is not None
    assert 0.8 < score < 0.9


def test_model_session_is_cached(monkeypatch, tmp_path):
    write_manifest(tmp_path)
    manager = ModelManager(tmp_path)
    first = object()
    monkeypatch.setattr(manager, "validate", lambda: (True, "AI deepfake model available"))
    monkeypatch.setattr("onnxruntime.InferenceSession", lambda *args, **kwargs: first)
    assert manager.load_image_model() is first
    assert manager.load_image_model() is first