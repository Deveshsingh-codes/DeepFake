from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from app.models.model_manager import ModelManager


class ImageModel:
    def __init__(self, model_directory: str | Path, manager: ModelManager | None = None):
        self.manager = manager or ModelManager(model_directory)
        self.session = None

    @property
    def status(self) -> str:
        return self.manager.status()["detail"]

    def preprocess(self, image: np.ndarray) -> np.ndarray:
        spec = self.manager.spec()
        if spec is None:
            raise RuntimeError("AI deepfake model unavailable")
        height, width = spec.input_size
        rgb = cv2.cvtColor(cv2.resize(image, (width, height), interpolation=cv2.INTER_LINEAR), cv2.COLOR_BGR2RGB)
        tensor = rgb.astype(np.float32) / 255.0
        tensor = (tensor - np.asarray(spec.mean, dtype=np.float32)) / np.asarray(spec.std, dtype=np.float32)
        return np.transpose(tensor, (2, 0, 1))[None, ...]

    def predict_array(self, image: np.ndarray) -> float | None:
        if image is None:
            return None
        if self.session is None:
            self.session = self.manager.load_image_model()
        if self.session is None:
            return None
        spec = self.manager.spec()
        if spec is None:
            return None
        try:
            input_meta = self.session.get_inputs()[0]
            output = self.session.run(None, {input_meta.name: self.preprocess(image)})[0]
            values = np.asarray(output, dtype=np.float32).reshape(-1)
            if values.size <= spec.fake_label_index or not np.all(np.isfinite(values)):
                return None
            probabilities = np.exp(values - np.max(values))
            probabilities /= probabilities.sum()
            return float(np.clip(probabilities[spec.fake_label_index], 0.0, 1.0))
        except (ValueError, TypeError, RuntimeError, OSError, IndexError):
            return None

    def predict(self, image_path: Path) -> float | None:
        image = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
        return self.predict_array(image) if image is not None else None
