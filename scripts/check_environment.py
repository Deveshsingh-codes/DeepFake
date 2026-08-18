from __future__ import annotations

import importlib.util
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.config import MODEL_DIR, ensure_directories, runtime_diagnostic
from app.models.model_manager import ModelManager


def main() -> int:
    ensure_directories()
    print("TruthLens AI environment diagnostics")
    print(runtime_diagnostic())
    if sys.version_info < (3, 11):
        print("ERROR: Python 3.11 or newer is required")
        return 1
    if sys.version_info >= (3, 14):
        print("WARNING: Python 3.14+ is outside the tested ML dependency range; use Python 3.12 or 3.13 for optional model support")
    for module in ("cv2", "numpy", "PIL"):
        print(f"{'OK' if importlib.util.find_spec(module) else 'MISSING'}: {module}")
    for module in ("openpyxl", "reportlab", "pytesseract", "onnxruntime"):
        print(f"{'OK' if importlib.util.find_spec(module) else 'OPTIONAL/MISSING'}: {module}")
    print(f"{'OK' if shutil.which('tesseract') else 'OPTIONAL/MISSING'}: tesseract OCR executable")
    print(f"MODEL: {ModelManager(MODEL_DIR).status()['detail']}")
    print("SQLite: built into Python")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())