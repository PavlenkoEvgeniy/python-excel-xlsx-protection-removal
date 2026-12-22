"""Application configuration and shared constants."""

from dataclasses import dataclass
from typing import Tuple

APP_DIR_NAME = "xlsx-unlocker"
SUPPORTED_LANGUAGES: Tuple[str, ...] = ("en", "ru")


@dataclass
class AppConfig:
    """Application configuration shared by the UI and the processing core."""

    name: str = "XLSX Unlocker"
    version: str = "0.1.0"
    settings_dir_name: str = APP_DIR_NAME
    supported_languages: Tuple[str, ...] = SUPPORTED_LANGUAGES
    default_check_updates: bool = True
    default_remove_sheet_protection: bool = True
    default_remove_protected_ranges: bool = False
    default_remove_workbook_protection: bool = False
    window_width: int = 980
    window_height: int = 640
    update_check_startup_delay_ms: int = 1500


config = AppConfig()
