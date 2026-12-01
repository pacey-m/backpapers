"""pytest setup: make the repo root importable (``import engine``) from any cwd.

All tests are offline: they build synthetic prices on real NYSE sessions
(pandas_market_calendars needs no network). Shared builders live in helpers.py.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS = Path(__file__).resolve().parent
for p in (str(ROOT), str(TESTS)):
    if p not in sys.path:
        sys.path.insert(0, p)
