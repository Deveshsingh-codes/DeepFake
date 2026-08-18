from __future__ import annotations

import tkinter as tk

from app.config import DATA_DIR, LOG_DIR, clean_temp, ensure_directories, load_settings
from app.database.database import Database
from app.gui.app_window import TruthLensApp
from app.utils.logging_config import configure_logging


def main() -> None:
    ensure_directories()
    clean_temp()
    settings = load_settings()
    logger = configure_logging(LOG_DIR, settings.logging_level)
    logger.info("TruthLens AI starting")
    database = Database(DATA_DIR / "truthlens.sqlite3")
    try:
        TruthLensApp(database).mainloop()
    except tk.TclError as error:
        logger.exception("Desktop GUI could not initialize")
        raise SystemExit(f"Desktop GUI unavailable: {error}. Use Python 3.12 or 3.13 with a working Tk installation.") from error


if __name__ == "__main__":
    main()