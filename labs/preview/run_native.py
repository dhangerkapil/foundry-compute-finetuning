"""Run the isolated x64 native demo with this repository's configuration loader."""
from pathlib import Path
import os
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    os.chdir(root)
    sys.path[:0] = [str(root), str(root / "harness")]
    from labs.preview.programmed_native import main
    main()
