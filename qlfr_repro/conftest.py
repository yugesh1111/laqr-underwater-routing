"""Make the uwsim package importable when pytest is started from the repository root or from qlfr_repro/."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
