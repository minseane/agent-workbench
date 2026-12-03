"""Zero-PYTHONPATH cross-platform launcher for Agent Workbench CLI."""
from pathlib import Path
import sys

_SRC = str(Path(__file__).resolve().parent / "src")
if sys.path[:1] != [_SRC]:
    sys.path[:] = [_SRC] + [entry for entry in sys.path if entry != _SRC]

from workbench_core.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
