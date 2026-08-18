from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from threading import Lock


@dataclass(frozen=True)
class ModelSpec:
    model_path: Path
    model_url: str
    sha256: str
    input_size: tuple[int, int]
    mean: tuple[float, float, float]
    std: tuple[float, float, float]
    fake_label_index: int
    labels: tuple[str, ...]
    license: str


class ModelManager:
    _session_cache: dict[str, object] = {}
    _cache_lock = Lock()

    def __init__(self, directory: str | Path):
        self.directory = Path(directory).expanduser().resolve()
        nested_directory = self.directory / "image_detector"
        if nested_directory.is_dir() and not (self.directory / "model.json").is_file():
            self.directory = nested_directory
        self.manifest_path = self.directory / "model.json"

    def _load_spec(self) -> ModelSpec:
        if not self.manifest_path.is_file():
            raise FileNotFoundError("model manifest is missing")
        values = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        required = {"model_file", "download_url", "sha256", "input_size", "mean", "std", "fake_label_index", "labels", "license"}
        missing = required.difference(values)
        if missing:
            raise ValueError(f"missing manifest fields: {', '.join(sorted(missing))}")
        return ModelSpec(
            self.directory / str(values["model_file"]),
            str(values["download_url"]),
            str(values["sha256"]).lower(),
            (int(values["input_size"][0]), int(values["input_size"][1])),
            tuple(float(item) for item in values["mean"]),
            tuple(float(item) for item in values["std"]),
            int(values["fake_label_index"]),
            tuple(str(item) for item in values["labels"]),
            str(values["license"]),
        )

    @staticmethod
    def _sha256(path: Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def validate(self) -> tuple[bool, str]:
        try:
            spec = self._load_spec()
        except (OSError, ValueError, json.JSONDecodeError) as error:
            return False, f"AI deepfake model unavailable: {error}"
        if not spec.model_path.is_file():
            return False, "AI deepfake model unavailable"
        if self._sha256(spec.model_path) != spec.sha256:
            return False, "AI deepfake model invalid: SHA-256 checksum mismatch"
        try:
            import onnxruntime as ort
            key = str(spec.model_path)
            with self._cache_lock:
                session = self._session_cache.get(key)
                if session is None:
                    session = ort.InferenceSession(key, providers=["CPUExecutionProvider"])
                    self._session_cache[key] = session
            if len(session.get_inputs()) != 1 or not session.get_inputs()[0].shape or not session.get_outputs():
                return False, "AI deepfake model invalid: unsupported ONNX input/output contract"
        except ImportError:
            return False, "AI deepfake model unavailable: ONNX runtime unavailable"
        except (OSError, RuntimeError, ValueError) as error:
            return False, f"AI deepfake model invalid: {error}"
        return True, "AI deepfake model available"

    def status(self) -> dict[str, str]:
        try:
            spec = self._load_spec()
        except FileNotFoundError:
            return {"status": "unavailable", "detail": "AI deepfake model unavailable"}
        except (OSError, ValueError, json.JSONDecodeError) as error:
            return {"status": "invalid", "detail": f"AI deepfake model invalid: {error}"}
        valid, detail = self.validate()
        state = "available" if valid else "invalid" if "invalid" in detail else "unavailable"
        return {"status": state, "detail": f"{detail} ({spec.model_path.name})"}

    def load_image_model(self):
        valid, _ = self.validate()
        if not valid:
            return None
        key = str(self._load_spec().model_path)
        with self._cache_lock:
            if key not in self._session_cache:
                import onnxruntime as ort
                self._session_cache[key] = ort.InferenceSession(key, providers=["CPUExecutionProvider"])
            return self._session_cache[key]

    def spec(self) -> ModelSpec | None:
        try:
            return self._load_spec()
        except (OSError, ValueError, json.JSONDecodeError):
            return None

    def model_path(self) -> Path:
        return self.directory / "image_detector" / "model.onnx"
