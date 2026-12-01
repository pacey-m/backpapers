"""Discover strategies/<id>/ folders and load their code.

A strategy folder holds ``meta.json`` (always) and ``strategy.py`` (required
when meta.status is "active"). Loading never executes strategy code; that
happens only in :func:`load_strategy_class`, which engine/validate.py calls
after the static (AST) safety checks have passed.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from dataclasses import dataclass
from pathlib import Path

from engine import config


@dataclass
class StrategyEntry:
    """One strategies/<id>/ folder.

    Attributes:
        id: folder name (must equal meta["id"]).
        dir: folder path.
        meta: parsed meta.json, or None if it could not be read.
        meta_error: why meta.json could not be read, else None.
        code: source of strategy.py, or None if absent.
        code_path: path to strategy.py (may not exist).
        code_hash: see :func:`code_hash`, or None if no code.
    """

    id: str
    dir: Path
    meta: dict | None
    meta_error: str | None
    code: str | None
    code_path: Path
    code_hash: str | None

    @property
    def status(self) -> str:
        """meta.status, or "failed" if meta.json is unreadable."""
        return (self.meta or {}).get("status", "failed")

    @property
    def is_benchmark(self) -> bool:
        return bool((self.meta or {}).get("is_benchmark", False))

    @property
    def name(self) -> str:
        return (self.meta or {}).get("name", self.id)


def code_hash(source: str) -> str:
    """sha256 of the source with line endings normalised to \\n, first 12 hex chars.

    Normalising line endings keeps the hash identical on a Windows checkout
    (CRLF) and on the Linux CI runner (LF), so the ledger never sees a fake
    "code change".
    """
    data = source.replace("\r\n", "\n").encode("utf-8")
    return hashlib.sha256(data).hexdigest()[:12]


def load_entry(folder: Path) -> StrategyEntry:
    """Read one strategy folder (meta.json + strategy.py) without executing anything."""
    meta, meta_error = None, None
    try:
        meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    except Exception as exc:
        meta_error = f"cannot read meta.json: {exc}"
    code_path = folder / "strategy.py"
    code = code_path.read_text(encoding="utf-8") if code_path.exists() else None
    return StrategyEntry(id=folder.name, dir=folder, meta=meta, meta_error=meta_error, code=code,
                         code_path=code_path, code_hash=code_hash(code) if code is not None else None)


def discover(strategies_dir: Path = config.STRATEGIES_DIR) -> list[StrategyEntry]:
    """All strategy folders (those containing meta.json), sorted by id."""
    folders = sorted(p for p in Path(strategies_dir).iterdir() if p.is_dir() and (p / "meta.json").exists())
    return [load_entry(p) for p in folders]


def load_strategy_class(entry: StrategyEntry) -> type:
    """Import strategy.py from its file path and return its ``Strategy`` class.

    Each strategy gets a unique module name (``backpapers_strategy_<id>``) so two
    strategies never clash. Raises AttributeError if no ``Strategy`` is defined.
    """
    mod_name = "backpapers_strategy_" + entry.id.replace("-", "_")
    spec = importlib.util.spec_from_file_location(mod_name, entry.code_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot import {entry.code_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = module
    try:
        spec.loader.exec_module(module)
    except Exception:
        sys.modules.pop(mod_name, None)
        raise
    return getattr(module, "Strategy")
