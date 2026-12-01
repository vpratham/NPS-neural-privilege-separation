"""Run from any directory without installing or shadowing the older packages."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from npb_core.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
