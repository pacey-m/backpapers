"""Ledger: registration, append-only rows, idempotence, and versioning without backfill."""
import json

import pandas as pd
import pytest

from engine import backtest as bt
from engine import config, ledger
from engine.calendar import next_session
from engine.data import make_market
from engine.interface import BaseStrategy
from helpers import synth_market

COST = config.COST_BPS + config.HALF_SPREAD_BPS       # no spread is stored for A and B


class Half(BaseStrategy):
    universe, rebalance, lookback = ["A", "B"], "M", 5

    def weights(self, prices, ctx):
        return {"A": 0.5, "B": 0.25}


class AllA(BaseStrategy):
    universe, rebalance, lookback = ["A", "B"], "M", 5

    def weights(self, prices, ctx):
        return {"A": 1.0}


class OnlyA(BaseStrategy):
    """Like AllA, but B is no longer in the universe."""
    universe, rebalance, lookback = ["A"], "M", 5

    def weights(self, prices, ctx):
        return {"A": 1.0}


@pytest.fixture(scope="module")
def mkt():
    return synth_market(end="2018-06-29", seed=5)


@pytest.fixture(scope="module")
def d(mkt):
    """Reported sessions (d[0] = 2018-01-02)."""
    return bt.run_backtest(Half(), mkt).returns.index


def cut(mkt, end) -> object:
    """The market as it looked after the close of ``end``."""
    idx = mkt.prices.index[mkt.prices.index <= end]
    return make_market(mkt.prices.loc[idx], mkt.rf.loc[idx])


def track(reg, tmp_path, mkt, end, cls=Half, code_hash="hash1"):
    m = cut(mkt, end)
    return ledger.track_strategy(reg, "s", code_hash, cls(), m, bt.run_backtest(cls(), m), tmp_path)


def test_register_append_idempotent(tmp_path, mkt, d):
    full = bt.run_backtest(Half(), mkt)
    reg = {}
    # Day 0: registration only, header-only CSV.
    n, _ = track(reg, tmp_path, mkt, d[10])
    assert n == 0 and reg["s"]["live_start"] == f"{d[10]:%Y-%m-%d}"
    assert reg["s"]["versions"][0]["settings"] == ledger.version_settings()
    assert (tmp_path / "s.csv").read_text() == "date,version,ret,cost,nav,weights\n"
    # Three sessions later: three rows, NAV chained from 1.0, identical to the backtest.
    n, _ = track(reg, tmp_path, mkt, d[13])
    assert n == 3
    rows = ledger.read_rows(tmp_path, "s")
    assert list(rows.index) == list(d[11:14])
    assert rows["ret"].tolist() == pytest.approx(full.returns.iloc[11:14].tolist(), abs=1e-12)
    # Same day again: nothing appended, file unchanged.
    before = (tmp_path / "s.csv").read_bytes()
    n, _ = track(reg, tmp_path, mkt, d[13])
    assert n == 0 and (tmp_path / "s.csv").read_bytes() == before
    # An outage (d[14]..d[29] missed) with unchanged code: the frozen code fills the gap,
    # continuing from the recorded holdings (incl. the Jan 31 rebalance), as the backtest does.
    n, _ = track(reg, tmp_path, mkt, d[30])
    assert n == 17 and (tmp_path / "s.csv").read_bytes().startswith(before)
    rows = ledger.read_rows(tmp_path, "s")
    assert rows["ret"].tolist() == pytest.approx(full.returns.iloc[11:31].tolist(), abs=1e-9)
    assert rows["version"].unique().tolist() == [1]


def test_code_change_after_gap_is_not_backfilled(tmp_path, mkt, d):
    reg = {}
    track(reg, tmp_path, mkt, d[10])
    track(reg, tmp_path, mkt, d[13])
    v1_rows = ledger.read_rows(tmp_path, "s")
    before = (tmp_path / "s.csv").read_bytes()
    # d[14]..d[29] not tracked (outage, or the strategy was broken); new code runs at d[30].
    n, note = track(reg, tmp_path, mkt, d[30], cls=AllA, code_hash="hash2")
    assert "version 2" in note and n == 17
    v2 = reg["s"]["versions"][-1]
    assert v2["code_hash"] == "hash2" and v2["from"] == f"{next_session(d[30]):%Y-%m-%d}"
    assert pd.Timestamp(v2["from"]) > d[30]            # never before the run that saw the change
    assert (tmp_path / "s.csv").read_bytes().startswith(before)
    rows = ledger.read_rows(tmp_path, "s")
    gap = rows.loc[d[14]:d[30]]
    # The gap belongs to version 1, holding its last recorded portfolio with no trades.
    assert gap["version"].unique().tolist() == [1] and (gap["cost"] == 0).all()
    h = json.loads(v1_rows["weights"].iloc[-1])
    r = mkt.prices.pct_change()
    for day, row in gap.iterrows():
        g = h["A"] * r.loc[day, "A"] + h["B"] * r.loc[day, "B"]
        assert row["ret"] == pytest.approx(g, abs=1e-9)
        h = {t: w * (1 + r.loc[day, t]) / (1 + g) for t, w in h.items()}

    # Next run: version 2's first row earns on the old holdings, then pays to trade into its target.
    n, _ = track(reg, tmp_path, mkt, d[32], cls=AllA, code_hash="hash2")
    rows = ledger.read_rows(tmp_path, "s")
    first = rows.loc[d[31]]
    assert n == 2 and rows["version"].tolist()[-2:] == [2, 2]
    g = h["A"] * r.loc[d[31], "A"] + h["B"] * r.loc[d[31], "B"]
    drifted = {t: w * (1 + r.loc[d[31], t]) / (1 + g) for t, w in h.items()}
    cost = COST / 1e4 * (abs(1.0 - drifted["A"]) + abs(drifted["B"])) * (1 + g)
    assert first["cost"] == pytest.approx(cost, abs=1e-12) and cost > 0
    assert first["ret"] == pytest.approx(g - cost, abs=1e-12)
    assert json.loads(first["weights"]) == {"A": 1.0}


def test_ticker_dropped_from_universe_is_sold(tmp_path, mkt, d):
    reg = {}
    track(reg, tmp_path, mkt, d[10])
    track(reg, tmp_path, mkt, d[13])
    track(reg, tmp_path, mkt, d[14], cls=OnlyA, code_hash="hash2")
    track(reg, tmp_path, mkt, d[16], cls=OnlyA, code_hash="hash2")
    rows = ledger.read_rows(tmp_path, "s")
    assert "B" in json.loads(rows.loc[d[14], "weights"])          # still held when the code changed
    assert json.loads(rows.loc[d[15], "weights"]) == {"A": 1.0}   # sold at the first v2 close
    assert rows.loc[d[15], "cost"] > 0


def test_settings_change_starts_a_new_version(tmp_path, mkt, d, monkeypatch):
    reg = {}
    track(reg, tmp_path, mkt, d[10])
    monkeypatch.setitem(config.CALENDARS["nyse"], "cost_bps", 10.0)
    _, note = track(reg, tmp_path, mkt, d[12])
    assert "cost_bps 1.0 -> 10.0" in note
    assert [v["version"] for v in reg["s"]["versions"]] == [1, 2]
    assert reg["s"]["versions"][-1]["settings"]["cost_bps"] == 10.0
    # Entries written before settings were recorded are compared on code_hash only.
    del reg["s"]["versions"][-1]["settings"]
    n, note = track(reg, tmp_path, mkt, d[13])
    assert "changed" not in note and len(reg["s"]["versions"]) == 2


def test_registry_roundtrip(tmp_path):
    reg = {"x": {"live_start": "2026-11-20", "versions": [
        {"version": 1, "code_hash": "abc", "from": "2026-11-20", "settings": ledger.version_settings()}]}}
    ledger.write_registry(reg, tmp_path)
    assert ledger.read_registry(tmp_path) == reg
    assert ledger.version_on(reg["x"], pd.Timestamp("2026-12-01")) == 1
