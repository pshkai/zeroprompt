"""Launch the live local version without changing the original submission."""
from pathlib import Path
import subprocess
import sys

if sys.version_info < (3,10):
    raise SystemExit('Python 3.10 or later is required.')
try:
    raise SystemExit(subprocess.call([sys.executable,'-B','backend/server.py',*sys.argv[1:]],
        cwd=Path(__file__).resolve().parent/'app'))
except KeyboardInterrupt:
    pass
