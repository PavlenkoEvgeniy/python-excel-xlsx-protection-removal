"""Source entry point: run XLSX Unlocker without installing the package."""

import sys
from pathlib import Path

if not getattr(sys, "frozen", False):
    sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from xlsx_unlocker.app import main  # noqa: E402

if __name__ == "__main__":
    main()
