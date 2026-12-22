"""Application bootstrap: logging, root window, and main loop."""

from __future__ import annotations

import logging
import sys
import tkinter as tk
from pathlib import Path

from . import __version__
from .config import config
from .logging_config import setup_logging
from .settings_store import SettingsStore, default_settings_path
from .ui import MainWindow

logger = logging.getLogger(__name__)


def default_log_file() -> Path:
    """Log next to the settings file in the platform config directory."""
    return default_settings_path().parent / "app.log"


def main() -> None:
    """Application entry point."""
    log_file = str(default_log_file())
    setup_logging(logging.INFO, log_file)
    logger.info(
        "Starting %s %s (Python %s, Tk %s, log %s)",
        config.name,
        __version__,
        sys.version.split()[0],
        tk.TkVersion,
        log_file,
    )
    root = tk.Tk()
    store = SettingsStore(default_settings_path())
    MainWindow(root, store)
    root.mainloop()
