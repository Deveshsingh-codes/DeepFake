from __future__ import annotations

import shutil
from pathlib import Path


def delete_analysis_data(*directories: Path) -> int:
    removed = 0
    for directory in directories:
        if directory.exists():
            for child in directory.iterdir():
                if child.is_file() or child.is_symlink():
                    child.unlink(missing_ok=True)
                    removed += 1
                elif child.is_dir():
                    shutil.rmtree(child)
                    removed += 1
    return removed