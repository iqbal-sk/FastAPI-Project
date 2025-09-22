import sys
import os
from pathlib import Path


# Ensure the project root (where `app/` lives) is on sys.path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Ensure tests run against an isolated SQLite DB
os.environ.setdefault("TESTING", "1")
test_db_path = ROOT / "test.db"
if test_db_path.exists():
    try:
        test_db_path.unlink()
    except Exception:
        pass
