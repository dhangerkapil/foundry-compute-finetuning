"""Expose the repository and its harness to the isolated cookbook interpreter."""
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    os.chdir(root)
    sys.path[:0] = [str(root), str(root / "harness")]
    from labs.lab06.demo import main
    main()
