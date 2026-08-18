from __future__ import annotations

import json
import shutil
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
MODEL_DIR = DATA_DIR / "models"
TEMP_DIR = DATA_DIR / "temp"
REPORT_DIR = ROOT / "reports"
LOG_DIR = ROOT / "logs"
SETTINGS_PATH = DATA_DIR / "settings.json"


@dataclass
class Settings:
    model_directory: str = str(MODEL_DIR)
    max_video_frames: int = 120
    frame_sampling_rate: float = 1.0
    retain_temp_hours: int = 0
    history_enabled: bool = True
    theme: str = "system"
    logging_level: str = "INFO"


def ensure_directories() -> None:
    for directory in (DATA_DIR, MODEL_DIR, TEMP_DIR, REPORT_DIR, LOG_DIR):
        directory.mkdir(parents=True, exist_ok=True)


def clean_temp() -> int:
    ensure_directories()
    removed = 0
    for child in TEMP_DIR.iterdir():
        if child.is_file() or child.is_symlink():
            child.unlink(missing_ok=True)
            removed += 1
        elif child.is_dir():
            shutil.rmtree(child)
            removed += 1
    return removed


def load_settings() -> Settings:
    ensure_directories()
    try:
        values = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
        return Settings(**{key: values[key] for key in asdict(Settings()) if key in values})
    except (OSError, ValueError, TypeError):
        return Settings()


def save_settings(settings: Settings) -> None:
    ensure_directories()
    SETTINGS_PATH.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")


def runtime_diagnostic() -> str:
    return f"Python {sys.version.split()[0]} on {sys.platform}"