from __future__ import annotations

import hashlib
import json
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL_DIR = ROOT / "data" / "models" / "image_detector"
MODEL_PATH = MODEL_DIR / "model_int8.onnx"
MANIFEST_PATH = MODEL_DIR / "model.json"
MODEL_URL = "https://huggingface.co/onnx-community/deepfake_vs_real_image_detection-ONNX/resolve/main/onnx/model_int8.onnx?download=true"
MODEL_SHA256 = "2b1dbf5051df2fc030eaaa9e8a93ad6e05e0746d4c11c50e79499f01e8c345ed"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def main() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    if MODEL_PATH.is_file() and sha256(MODEL_PATH) != MODEL_SHA256:
        raise SystemExit("Existing model checksum mismatch; remove it manually before retrying.")
    if not MODEL_PATH.is_file():
        print("Downloading the explicitly selected Apache-2.0 deepfake detector...")
        temporary = MODEL_PATH.with_suffix(".download")
        try:
            urllib.request.urlretrieve(MODEL_URL, temporary)
            if sha256(temporary) != MODEL_SHA256:
                temporary.unlink(missing_ok=True)
                raise SystemExit("Downloaded model checksum mismatch; file was removed.")
            temporary.replace(MODEL_PATH)
        except (OSError, urllib.error.URLError) as error:
            temporary.unlink(missing_ok=True)
            raise SystemExit(f"Model download failed: {error}") from error
    manifest = {"model_file": MODEL_PATH.name, "download_url": MODEL_URL, "sha256": MODEL_SHA256, "input_size": [224, 224], "mean": [0.5, 0.5, 0.5], "std": [0.5, 0.5, 0.5], "fake_label_index": 1, "labels": ["Real", "Fake"], "license": "Apache-2.0"}
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Verified model ready at {MODEL_PATH}")


if __name__ == "__main__":
    main()