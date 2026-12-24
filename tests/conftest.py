"""pytest setup: make the repo root importable (``import engine``) from any cwd.

All tests are offline: they build synthetic prices on real NYSE sessions
(pandas_market_calendars needs no network). Shared builders live in helpers.py.
"""
import itertools
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TESTS = Path(__file__).resolve().parent
for p in (str(ROOT), str(TESTS)):
    if p not in sys.path:
        sys.path.insert(0, p)

_COUNT = itertools.count()


@pytest.fixture(autouse=True)
def _own_data_folders(tmp_path_factory, monkeypatch):
    """No test reads or writes the real data vault or data/cache: each gets its own, not yet existing, folders."""
    from engine import config
    base = tmp_path_factory.getbasetemp() / f"data-{next(_COUNT)}"
    monkeypatch.setattr(config, "VAULT_DIR", base / "vault")
    monkeypatch.setattr(config, "FUTURES_DATA_DIR", base / "vault" / "data" / "futures")
    monkeypatch.setattr(config, "CACHE_DIR", base / "cache")


@pytest.fixture(autouse=True)
def _no_alpaca_keys(monkeypatch):
    """No test asks Alpaca for anything, even where a .env file holds real keys."""
    from engine import alpaca
    monkeypatch.setattr(alpaca, "api_keys", lambda: None)
