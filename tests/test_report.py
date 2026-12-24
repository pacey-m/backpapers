"""End to end on synthetic data: run_library -> ledger -> write_results.

Checks that every results file is strict JSON (no NaN) with the keys
docs/RESULTS_FORMAT.md requires, and that track.py's ledger step is idempotent.
"""
import json

import numpy as np
import pandas as pd
import pytest

import track
from engine import calendar as cal
from engine import config, metrics, report
from engine import library as lib
from engine.data import make_market
from engine.loader import discover
from helpers import strategy_code, synth_prices, valid_meta, write_strategy

INDEX_KEYS = {"generated_at", "oos_start", "data_start", "data_end", "n_trials", "benchmark_id", "backtests",
              "config", "strategies"}
ROW_KEYS = {"id", "name", "status", "status_reason", "origin", "verified", "is_benchmark", "category",
            "asset_class", "instruments", "rebalance", "calendar", "summary", "paper", "backtest", "live", "decay",
            "deflated_sharpe", "turnover", "breakeven_bps", "cluster"}
DETAIL_KEYS = {"id", "meta", "code", "code_hash", "status", "error", "validation", "backtest", "live",
               "decay", "factors", "current_weights"}
BACKTEST_KEYS = {"start", "end", "start_note", "cost_bps", "calendar", "periods_per_year", "benchmark_id", "stats",
                 "benchmark_stats", "equity", "drawdown", "annual_returns", "monthly_returns"}
DECAY_KEYS = {"paper_sharpe", "paper_sharpe_checked", "paper_sample_end", "publication_year", "oos_start", "oos_sharpe", "in_sample",
              "out_of_sample", "post_sample_start", "post_sample_sharpe", "delta", "ratio"}
PERIOD_KEYS = {"start", "end", "days", "total_return", "cagr", "vol", "sharpe", "max_drawdown",
               "benchmark_total_return", "benchmark_sharpe"}
INDEX_DECAY_KEYS = {"paper_sharpe", "paper_sharpe_checked", "oos_start", "oos_sharpe", "delta"}


def strict_load(path):
    def bad(c):
        raise ValueError(f"{path.name}: non-strict JSON constant {c}")
    return json.loads(path.read_text(encoding="utf-8"), parse_constant=bad)


@pytest.fixture
def library(tmp_path):
    sdir = tmp_path / "strategies"
    write_strategy(sdir, config.BENCHMARK_ID, strategy_code(["SPY"], "return {'SPY': 1.0}"),
                   valid_meta(config.BENCHMARK_ID, ["SPY"], is_benchmark=True))
    write_strategy(sdir, "alpha-a-2010", strategy_code(["A", "B"], "return {'A': 0.6, 'B': 0.3}"),
                   valid_meta("alpha-a-2010", ["A", "B"]))
    write_strategy(sdir, "beta-b-2011", strategy_code(["A", "B"], "return {'A': -0.5, 'B': 1.2}", rebalance="W"),
                   valid_meta("beta-b-2011", ["A", "B"], rebalance="W"))
    write_strategy(sdir, "broken-c-2012", strategy_code(["A"], "return {}", extra="import os\n"),
                   valid_meta("broken-c-2012", ["A"]))
    write_strategy(sdir, "stub-d-2013", None, valid_meta("stub-d-2013", [], status="not_replicable"))
    return discover(sdir)


def market_until(end):
    px = synth_prices(("SPY", "A", "B"), start="2016-06-01", end=end, seed=7)
    rng = np.random.default_rng(8)
    factors = pd.DataFrame(rng.normal(0, 0.01, (len(px), 6)), index=px.index, columns=config.FACTOR_NAMES)
    factors["RF"] = 0.00005
    return make_market(px, 0.00005, factors)


def test_run_library_reuses_unchanged_runs(tmp_path, library, monkeypatch):
    """run.py's cache: the same library on the same data is not backtested again, and gives the same results."""
    cache = tmp_path / "runs-cache"
    mkt = market_until("2019-03-29")
    first = lib.run_library(library, mkt, cache_dir=cache, workers=1)
    calls = []
    real = lib.run_one
    monkeypatch.setattr(lib, "run_one", lambda e, m: calls.append(e.id) or real(e, m))
    again = lib.run_library(library, mkt, cache_dir=cache, workers=1)
    assert calls == []
    assert [(r.id, r.status, r.error) for r in again] == [(r.id, r.status, r.error) for r in first]
    for a, b in zip(first, again):
        if a.ok:
            pd.testing.assert_series_equal(a.result.returns, b.result.returns)
            assert b.strategy_cls is not None and b.strategy_cls.universe == a.strategy_cls.universe
    out1, out2 = tmp_path / "r1", tmp_path / "r2"
    report.write_results(first, mkt, out_dir=out1, ledger_dir=tmp_path / "ledger")
    report.write_results(again, mkt, out_dir=out2, ledger_dir=tmp_path / "ledger")
    for name in ("returns.json", "correlation.json"):
        assert (out1 / name).read_text() == (out2 / name).read_text()
    # One more day of data: the backtests are carried on (tests/test_extend.py); only the broken
    # strategy (fails validation) and the stub (no backtest) go through run_one again.
    lib.run_library(library, market_until("2019-04-01"), cache_dir=cache, workers=1)
    assert sorted(calls) == ["broken-c-2012", "stub-d-2013"]
    assert lib.LAST_REUSE["extended"] == 3


def test_finished_runs_are_cached_one_by_one_so_a_run_cut_short_keeps_its_progress(tmp_path, library, monkeypatch):
    cache = tmp_path / "runs-cache"
    mkt = market_until("2019-03-29")
    real = lib.run_one
    done = []

    def stop_after_two(e, m):
        if len(done) == 2:
            raise KeyboardInterrupt          # the step's time limit
        done.append(e.id)
        return real(e, m)

    monkeypatch.setattr(lib, "run_one", stop_after_two)
    with pytest.raises(KeyboardInterrupt):
        lib.run_library(library, mkt, cache_dir=cache, workers=1)
    assert sorted(p.stem for p in cache.glob("*.run")) == sorted(done)

    calls = []
    monkeypatch.setattr(lib, "run_one", lambda e, m: calls.append(e.id) or real(e, m))
    lib.run_library(library, mkt, cache_dir=cache, workers=1)
    assert sorted(calls) == sorted(e.id for e in library if e.id not in done)


def test_a_new_ticker_or_one_changed_series_reruns_only_the_strategies_that_read_it(tmp_path, library, monkeypatch):
    """The cache key covers a strategy's own instruments: a strategy bringing a new ticker
    (or a revised price of one ticker) does not make the whole library run again."""
    cache = tmp_path / "runs-cache"
    mkt = market_until("2019-03-29")
    lib.run_library(library, mkt, cache_dir=cache, workers=1)
    calls = []
    real = lib.run_one
    monkeypatch.setattr(lib, "run_one", lambda e, m: calls.append(e.id) or real(e, m))

    wider = mkt.prices.copy()
    wider["NEW"] = wider["A"] * 1.1                                  # a ticker a new strategy brought
    lib.run_library(library, make_market(wider, 0.00005, mkt.factors), cache_dir=cache, workers=1)
    assert calls == []

    revised = mkt.prices.copy()
    revised.iloc[-5, revised.columns.get_loc("B")] *= 1.01           # B corrected in the last days
    lib.run_library(library, make_market(revised, 0.00005, mkt.factors), cache_dir=cache, workers=1)
    assert calls == [] and lib.LAST_REUSE["extended"] == 2            # carried on from before the correction

    revised.iloc[-200, revised.columns.get_loc("B")] *= 1.01          # an old price of B changes
    lib.run_library(library, make_market(revised, 0.00005, mkt.factors), cache_dir=cache, workers=1)
    assert sorted(calls) == ["alpha-a-2010", "beta-b-2011"]           # they hold B; SPY's benchmark does not
    assert lib.LAST_REUSE["why"] == {"older data": 2}

    calls.clear()
    other_factors = mkt.factors.copy()
    other_factors.iloc[0, 0] += 0.001                                 # the factors only describe results
    lib.run_library(library, make_market(revised, 0.00005, other_factors), cache_dir=cache, workers=1)
    assert calls == [] and lib.LAST_REUSE["reused"] == len(library)


def test_another_markets_new_day_does_not_rerun_this_markets_strategies(tmp_path, library, monkeypatch):
    """An NYSE strategy reads only the NYSE market: a new crypto day leaves its key as it was."""
    cache = tmp_path / "runs-cache"
    mkt = market_until("2019-03-29")

    def with_crypto(end):
        btc = synth_prices(("BTC-USD",), start="2016-06-01", end=end, seed=3, calendar=cal.CRYPTO)
        return make_market(mkt.prices, 0.00005, mkt.factors, crypto=make_market(btc, 0.0, calendar=cal.CRYPTO))

    lib.run_library(library, with_crypto("2019-03-29"), cache_dir=cache, workers=1)
    calls = []
    real = lib.run_one
    monkeypatch.setattr(lib, "run_one", lambda e, m: calls.append(e.id) or real(e, m))
    lib.run_library(library, with_crypto("2019-03-30"), cache_dir=cache, workers=1)
    assert calls == []
    assert lib.LAST_REUSE == {"reused": len(library), "rerun": 0, "extended": 0, "why": {}}


def test_run_library_in_parallel_gives_the_same_runs(library, caplog):
    mkt = market_until("2019-03-29")
    one = lib.run_library(library, mkt, workers=1)
    two = lib.run_library(library, mkt, workers=2)
    assert "parallel backtests stopped" not in caplog.text      # really ran in the worker processes
    assert [(r.id, r.status, r.error) for r in two] == [(r.id, r.status, r.error) for r in one]
    for a, b in zip(one, two):
        assert a.validation == b.validation
        if a.ok:
            pd.testing.assert_series_equal(a.result.returns, b.result.returns)
            pd.testing.assert_frame_equal(a.result.holdings, b.result.holdings)
            assert b.strategy_cls is not None and b.strategy_cls.universe == a.strategy_cls.universe


def test_results_files_are_strict_json_with_required_keys(tmp_path, library):
    mkt = market_until("2019-03-29")
    runs = lib.run_library(library, mkt)
    status = {r.id: r.status for r in runs}
    assert status == {config.BENCHMARK_ID: "active", "alpha-a-2010": "active", "beta-b-2011": "active",
                      "broken-c-2012": "failed", "stub-d-2013": "not_replicable"}
    out, led = tmp_path / "results", tmp_path / "ledger"
    report.write_results(runs, mkt, out_dir=out, ledger_dir=led)

    index = strict_load(out / "index.json")
    assert set(index) == INDEX_KEYS and index["n_trials"] == 2
    assert index["data_start"] == "2018-01-02" and index["data_end"] == "2019-03-29"
    for row in index["strategies"]:
        assert set(row) == ROW_KEYS and set(row["decay"]) == INDEX_DECAY_KEYS
    assert index["config"]["oos_min_days"] == config.OOS_MIN_DAYS
    rows = {r["id"]: r for r in index["strategies"]}
    assert "imports" in rows["broken-c-2012"]["status_reason"]
    assert rows["alpha-a-2010"]["deflated_sharpe"] is not None and rows["alpha-a-2010"]["cluster"] is not None

    for sid in rows:
        d = strict_load(out / "strategies" / f"{sid}.json")
        assert set(d) == DETAIL_KEYS and set(d["decay"]) == DECAY_KEYS
        if rows[sid]["status"] == "active":
            # helpers.valid_meta papers are from 2010: the whole backtest is out of sample
            assert d["decay"]["in_sample"] is None and set(d["decay"]["out_of_sample"]) == PERIOD_KEYS
            assert d["decay"]["oos_sharpe"] == d["backtest"]["stats"]["sharpe"]
            assert (d["decay"]["out_of_sample"]["benchmark_sharpe"] is None) == (sid == config.BENCHMARK_ID)
            assert set(d["backtest"]) == BACKTEST_KEYS
            assert set(d["backtest"]["stats"]) == set(metrics.STAT_KEYS)
            assert d["backtest"]["equity"]["dates"][0] == "2018-01-02"
            assert len(d["backtest"]["equity"]["values"]) == len(d["backtest"]["equity"]["benchmark"])
            assert d["factors"] is not None and set(d["factors"]["betas"]) == set(config.FACTOR_NAMES)
            assert d["current_weights"]["date"] == "2019-03-29"
            # last executed rebalance: M decides 2019-02-28 -> executes 03-01 (the 03-29 order is still
            # pending); W decides Fri 2019-03-22 -> executes Mon 03-25
            want = {"beta-b-2011": "2019-03-25"}.get(sid, "2019-03-01")
            assert d["current_weights"]["last_rebalance"] == want
        else:
            assert d["backtest"] is None and d["current_weights"] is None
    assert strict_load(out / "strategies" / "spy-buy-hold.json")["backtest"]["benchmark_stats"] is None
    stub = strict_load(out / "strategies" / "stub-d-2013.json")
    assert stub["code"] is None and stub["live"] is None and stub["factors"] is None

    ret = strict_load(out / "returns.json")
    assert set(ret["series"]) == {config.BENCHMARK_ID, "alpha-a-2010", "beta-b-2011"}
    assert all(len(v) == len(ret["dates"]) for v in ret["series"].values()) and len(ret["rf"]) == len(ret["dates"])
    corr = strict_load(out / "correlation.json")
    assert len(corr["matrix"]) == len(corr["ids"]) == 3
    assert sorted(m for c in corr["clusters"] for m in c["members"]) == sorted(corr["ids"])


def test_late_start_strategy_in_results(tmp_path):
    """An instrument that starts trading in 2019: its strategy starts late, compared on the same dates."""
    sdir = tmp_path / "strategies"
    write_strategy(sdir, config.BENCHMARK_ID, strategy_code(["SPY"], "return {'SPY': 1.0}"),
                   valid_meta(config.BENCHMARK_ID, ["SPY"], is_benchmark=True))
    write_strategy(sdir, "late-l-2010", strategy_code(["A", "B"], "return {'A': 0.5, 'B': 0.5}"),
                   valid_meta("late-l-2010", ["A", "B"]))
    mkt = market_until("2022-12-30")
    mkt.prices.loc[mkt.prices.index < pd.Timestamp("2019-06-03"), "B"] = np.nan
    runs = lib.run_library(discover(sdir), mkt)
    assert all(r.ok for r in runs), [r.error for r in runs]
    out = tmp_path / "results"
    report.write_results(runs, mkt, out_dir=out, ledger_dir=tmp_path / "ledger")

    d = strict_load(out / "strategies" / "late-l-2010.json")
    start = d["backtest"]["start"]
    assert "2019-06" < start < "2019-12" and d["backtest"]["start_note"].startswith("B is priced only from 2019-06-03")
    eq = d["backtest"]["equity"]
    assert eq["dates"][0] == start and len(eq["benchmark"]) == len(eq["values"])   # benchmark on the same dates
    assert d["decay"]["out_of_sample"]["start"] == start
    row = {r["id"]: r for r in strict_load(out / "index.json")["strategies"]}["late-l-2010"]
    assert row["backtest"]["start"] == start and row["backtest"]["start_note"] == d["backtest"]["start_note"]
    spy = strict_load(out / "strategies" / f"{config.BENCHMARK_ID}.json")["backtest"]
    assert spy["start"] == "2018-01-02" and spy["start_note"] is None

    ret = strict_load(out / "returns.json")
    k = ret["dates"].index(start)
    series = ret["series"]["late-l-2010"]
    assert all(x is None for x in series[:k]) and None not in series[k:]
    corr = strict_load(out / "correlation.json")
    assert all(x is not None for row_ in corr["matrix"] for x in row_)   # on the overlapping dates


def test_track_registers_then_appends_and_is_idempotent(tmp_path, library):
    led, out = tmp_path / "ledger", tmp_path / "results"
    day1 = market_until("2019-01-31")
    notes = track.track_runs(lib.run_library(library, day1), day1, led)
    assert "registered" in notes["alpha-a-2010"] and "broken-c-2012" in notes  # failed one is reported, not tracked
    reg = json.loads((led / "registry.json").read_text())
    assert set(reg) == {config.BENCHMARK_ID, "alpha-a-2010", "beta-b-2011"}
    assert reg["alpha-a-2010"]["live_start"] == "2019-01-31"

    day2 = market_until("2019-03-29")   # 40 sessions later (19 in Feb, 21 in Mar)
    runs2 = lib.run_library(library, day2)
    track.track_runs(runs2, day2, led)
    csv_before = (led / "alpha-a-2010.csv").read_bytes()
    reg_before = (led / "registry.json").read_bytes()
    notes = track.track_runs(runs2, day2, led)       # same day again
    assert "appended 0" in notes["alpha-a-2010"]
    assert (led / "alpha-a-2010.csv").read_bytes() == csv_before
    assert (led / "registry.json").read_bytes() == reg_before

    report.write_results(runs2, day2, out_dir=out, ledger_dir=led)
    live = strict_load(out / "strategies" / "alpha-a-2010.json")["live"]
    assert live["start"] == "2019-01-31" and live["end"] == "2019-03-29" and live["days"] == 40
    assert live["stats"] is not None and set(live["stats"]) == set(metrics.STAT_KEYS)
    assert len(live["recent"]) == 30 and live["recent"][-1]["date"] == "2019-03-29"
    assert live["recent"][-1]["version"] == 1
    assert [v["version"] for v in live["versions"]] == [1] and live["versions"][0]["from"] == "2019-01-31"
    assert live["versions"][0]["settings"]["cost_bps"] == config.DEFAULT_COST_BPS


def test_last_rebalance_is_null_without_an_executed_rebalance():
    from engine.backtest import BacktestResult

    idx = pd.DatetimeIndex(["2018-01-02", "2018-01-03"])
    zero = pd.Series(0.0, index=idx)
    res = BacktestResult(returns=zero, gross=zero, costs=zero, trades=zero,
                         holdings=pd.DataFrame({"A": [1.0, 1.0]}, index=idx), rf=zero,
                         decisions=[pd.Timestamp("2017-12-28"), pd.Timestamp("2018-01-03")])
    cw = report.current_weights(res)
    assert cw["last_rebalance"] is None  # 12-28 executed before reporting; 01-03's order is pending
    assert cw["weights"] == {"A": 1.0} and cw["cash"] == 0.0


def test_invalid_not_replicable_meta_fails(tmp_path):
    meta = valid_meta("nr-x-2020", ["SPY"], status="not_replicable")   # must have no instruments
    del meta["rules"]
    entry = discover(write_strategy(tmp_path, "nr-x-2020", None, meta).parent)[0]
    run = lib.run_one(entry, None)
    assert run.status == "failed" and run.error.startswith("meta.json invalid")
    assert "rules" in run.error and "instruments" in run.error
    assert not run.validation["passed"]


def test_bad_ticker_fails_only_its_strategy(tmp_path):
    """A ticker with no data (typo, delisted) must not stop the other strategies."""
    from engine import calendar as cal
    from engine import data


    def provider(ticker, start):
        if ticker == "ZZZQX":
            raise RuntimeError("Yahoo download failed for ZZZQX: empty response")
        idx = cal.sessions(start, "2019-03-29")
        level = 2.0 if ticker == config.RISK_FREE_TICKER else 100.0
        return pd.Series(level + np.arange(len(idx)) * 0.001, index=idx, name=ticker)

    sdir = tmp_path / "strategies"
    write_strategy(sdir, "good-a-2010", strategy_code(["A"], "return {'A': 1.0}"), valid_meta("good-a-2010", ["A"]))
    write_strategy(sdir, "typo-b-2011", strategy_code(["A", "ZZZQX"], "return {'A': 1.0}"),
                   valid_meta("typo-b-2011", ["A", "ZZZQX"]))
    entries = discover(sdir)
    mkt = data.load_market(lib.required_tickers(entries), now_utc=pd.Timestamp("2019-03-30", tz="UTC"),
                           provider=provider, with_factors=False)
    assert "ZZZQX" not in mkt.prices.columns
    runs = {r.id: r for r in lib.run_library(entries, mkt)}
    assert runs["good-a-2010"].ok
    assert runs["typo-b-2011"].status == "failed" and "ZZZQX: no price data was downloaded" in runs["typo-b-2011"].error
