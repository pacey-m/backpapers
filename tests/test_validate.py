"""The validation gate accepts good code and rejects each kind of bad code."""
import json

import pandas as pd
import pytest

import engine.validate
from engine.loader import load_entry
from engine.validate import validate, validate_folder
from helpers import strategy_code, synth_market, synth_prices, valid_meta, write_strategy
from engine.data import make_market


@pytest.fixture(scope="module")
def market():
    return synth_market()


def run(tmp_path, market, code, instruments=("A", "B"), rebalance="M", sid="test-x-2020"):
    folder = write_strategy(tmp_path, sid, code, valid_meta(sid, list(instruments), rebalance))
    report, cls = validate(load_entry(folder), market)
    return report, {c["name"]: c for c in report["checks"]}, cls


def test_good_strategy_passes_every_check(tmp_path, market):
    code = strategy_code(["A", "B"], "r = prices.iloc[-1] / prices.iloc[0] - 1\n"
                                     "return {'A': 0.5 if r['A'] > 0 else 0.0, 'B': 0.25}")
    report, checks, cls = run(tmp_path, market, code)
    assert report["passed"], report
    assert len(checks) == 9 and cls is not None


def test_rejects_os_import_without_executing_it(tmp_path, market):
    marker = tmp_path / "pwned.txt"
    code = strategy_code(["A", "B"], "return {}", extra=f"import os\nopen({str(marker)!r}, 'w').write('x')\n")
    report, checks, cls = run(tmp_path, market, code)
    assert not report["passed"] and cls is None
    assert not checks["imports"]["passed"] and "import os" in checks["imports"]["detail"]
    assert not checks["forbidden_calls"]["passed"]
    assert checks["interface"]["detail"].startswith("skipped")
    assert not marker.exists()  # the module was never imported


@pytest.mark.parametrize("snippet,word", [
    ("x = eval('1')", "eval"),
    ("x = np.random.rand()", "random"),
    ("x = pd.read_csv('a.csv')", "read_csv"),
    ("x = pd.Timestamp.now()", "now"),
    ("x = prices.__class__", "__class__"),
])
def test_rejects_forbidden_calls(tmp_path, market, snippet, word):
    report, checks, _ = run(tmp_path, market, strategy_code(["A", "B"], snippet + "\nreturn {}"))
    assert not checks["forbidden_calls"]["passed"] and word in checks["forbidden_calls"]["detail"]


@pytest.mark.parametrize("extra,snippet,word", [
    # names imported with `from numpy/pandas import ...` follow the attribute rules
    ("from pandas import read_parquet\n", "x = read_parquet('data/cache/A.parquet')", "read_parquet"),
    ("from numpy import random as rnd\n", "x = rnd.default_rng(1).normal()", "random"),
    ("from pandas import io as pio\n", "x = pio.common", "io"),
    ("from numpy import load\n", "x = load('a.npy')", "load"),
    # the wall clock through a string argument
    ("", "t = pd.Timestamp('now')", "'now'"),
    ("", "t = np.datetime64('today')", "'today'"),
    # file writes not covered by to_csv & co.
    ("", "prices.to_string(buf='out.txt')", "to_string"),
    ("", "prices.to_numpy().dump('out.npy')", "dump"),
    # frame walking up to the engine's full price history
    ("", "g = (x for x in [1])\nf = g.gi_frame.f_back", "gi_frame"),
    ("", "f = ctx.f_back", "f_back"),
    ("", "x = pd.eval('px', level=3)", "eval"),
    ("", "x = '{0.gi_frame}'.format(ctx)", "format"),
    ("import dataclasses\n", "x = dataclasses.inspect", "inspect"),
])
def test_rejects_import_clock_io_and_frame_bypasses(tmp_path, market, extra, snippet, word):
    report, checks, cls = run(tmp_path, market, strategy_code(["A", "B"], snippet + "\nreturn {}", extra=extra))
    assert not report["passed"] and cls is None
    assert not checks["forbidden_calls"]["passed"] and word in checks["forbidden_calls"]["detail"]


def test_rejects_star_import(tmp_path, market):
    _, checks, _ = run(tmp_path, market, strategy_code(["A", "B"], "return {}", extra="from numpy import *\n"))
    assert not checks["imports"]["passed"] and "import *" in checks["imports"]["detail"]


def test_rejects_nan_weights(tmp_path, market):
    _, checks, _ = run(tmp_path, market, strategy_code(["A", "B"], "return {'A': float('nan')}"))
    assert not checks["weights_sane"]["passed"] and "finite" in checks["weights_sane"]["detail"]
    assert checks["deterministic"]["passed"]   # NaN is not reported as non-determinism too


def test_rejects_5x_leverage(tmp_path, market):
    _, checks, _ = run(tmp_path, market, strategy_code(["A", "B"], "return {'A': 5.0}"))
    assert not checks["weights_sane"]["passed"] and "MAX_GROSS_LEVERAGE" in checks["weights_sane"]["detail"]


def test_rejects_unknown_ticker(tmp_path, market):
    _, checks, _ = run(tmp_path, market, strategy_code(["A", "B"], "return {'QQQ': 0.5}"))
    assert not checks["weights_sane"]["passed"] and "QQQ" in checks["weights_sane"]["detail"]


def test_rejects_nondeterminism_via_counter(tmp_path, market):
    code = strategy_code(["A", "B"], "self.n = self.n + 1 if hasattr(self, 'n') else 1\n"
                                     "return {'A': 0.5 if self.n % 2 else 0.25}")
    _, checks, _ = run(tmp_path, market, code)
    assert checks["weights_sane"]["passed"]
    assert not checks["deterministic"]["passed"]


def test_rejects_input_mutation(tmp_path, market):
    _, checks, _ = run(tmp_path, market, strategy_code(["A", "B"], "prices.iloc[0, 0] = 0.0\nreturn {}"))
    assert not checks["no_input_mutation"]["passed"]


def test_rejects_universe_mismatch_and_bad_interface(tmp_path, market):
    _, checks, _ = run(tmp_path, market, strategy_code(["A"], "return {}"), instruments=("A", "B"))
    assert not checks["universe_matches_instruments"]["passed"]
    _, checks, _ = run(tmp_path, market, strategy_code(["A", "B"], "return {}", rebalance="Q"))
    assert not checks["interface"]["passed"] and "rebalance" in checks["interface"]["detail"]


def test_rejects_bad_meta(tmp_path, market):
    meta = valid_meta("test-x-2020", ["A", "B"])
    meta["category"] = "astrology"
    folder = write_strategy(tmp_path, "test-x-2020", strategy_code(["A", "B"], "return {}"), meta)
    report, _ = validate(load_entry(folder), market)
    assert not report["checks"][0]["passed"] and "category" in report["checks"][0]["detail"]


ALL_CHECKS = ["meta_schema", "imports", "forbidden_calls", "interface", "universe_matches_instruments",
              "data_coverage", "weights_sane", "deterministic", "no_input_mutation"]
GOOD_BODY = "return {'A': 0.5, 'B': 0.25}"


def test_validate_folder_good(tmp_path, market):
    folder = write_strategy(tmp_path, "good-x-2020", strategy_code(["A", "B"], GOOD_BODY),
                            valid_meta("good-x-2020", ["A", "B"]))
    report = validate_folder(folder, market)
    assert report["passed"], report
    assert [c["name"] for c in report["checks"]] == ALL_CHECKS


def test_validate_folder_syntax_error_is_a_failed_check(tmp_path, market):
    code = strategy_code(["A", "B"], GOOD_BODY) + "    def broken(:\n"
    folder = write_strategy(tmp_path, "syn-x-2020", code, valid_meta("syn-x-2020", ["A", "B"]))
    report = validate_folder(folder, market)
    checks = {c["name"]: c for c in report["checks"]}
    assert not report["passed"] and list(checks) == ALL_CHECKS
    assert checks["meta_schema"]["passed"]
    assert not checks["imports"]["passed"] and "syntax error" in checks["imports"]["detail"]
    assert checks["forbidden_calls"]["detail"].startswith("skipped")


def test_validate_folder_missing_meta_and_missing_folder(tmp_path, market):
    folder = write_strategy(tmp_path, "nometa-x-2020", strategy_code(["A", "B"], GOOD_BODY), {})
    (folder / "meta.json").unlink()
    report = validate_folder(folder, market)
    checks = {c["name"]: c for c in report["checks"]}
    assert not report["passed"] and list(checks) == ALL_CHECKS
    assert not checks["meta_schema"]["passed"] and "meta.json" in checks["meta_schema"]["detail"]
    report = validate_folder(tmp_path / "does-not-exist", market)   # never raises
    assert not report["passed"] and "strategy.py is missing" in report["checks"][1]["detail"]


def test_validate_folder_loads_market_only_when_needed(tmp_path, market, monkeypatch):
    calls = []

    def fake_load_market(tickers, **kw):
        calls.append(sorted(tickers))
        return market

    monkeypatch.setattr(engine.validate, "load_market", fake_load_market)
    good = write_strategy(tmp_path, "good-x-2020", strategy_code(["A", "B"], GOOD_BODY),
                          valid_meta("good-x-2020", ["A", "B"]))
    bad = write_strategy(tmp_path, "bad-x-2020", strategy_code(["A", "B"], "return {}", extra="import os\n"),
                         valid_meta("bad-x-2020", ["A", "B"]))
    assert validate_folder(good)["passed"] and calls == [["A", "B"]]
    assert not validate_folder(bad)["passed"] and len(calls) == 1   # static failure: no download

    def failing_load_market(tickers, **kw):
        raise RuntimeError("offline")

    monkeypatch.setattr(engine.validate, "load_market", failing_load_market)
    checks = {c["name"]: c for c in validate_folder(good)["checks"]}
    assert not checks["data_coverage"]["passed"] and "offline" in checks["data_coverage"]["detail"]


def test_validate_folder_not_replicable_checks_meta_only(tmp_path, market):
    folder = write_strategy(tmp_path, "nr-x-2020", None, valid_meta("nr-x-2020", [], status="not_replicable"))
    report = validate_folder(folder, market)
    assert report["passed"] and [c["name"] for c in report["checks"]] == ["meta_schema"]


def test_validate_cli(tmp_path, market, monkeypatch, capsys):
    monkeypatch.setattr(engine.validate, "load_market", lambda tickers, **kw: market)
    good = write_strategy(tmp_path, "good-x-2020", strategy_code(["A", "B"], GOOD_BODY),
                          valid_meta("good-x-2020", ["A", "B"]))
    assert engine.validate.main([str(good)]) == 0
    out = capsys.readouterr().out
    assert out.startswith("validation for good-x-2020: PASS") and "[PASS] no_input_mutation" in out
    (good / "meta.json").unlink()
    assert engine.validate.main([str(good), "--json"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["passed"] is False and report["checks"][0]["name"] == "meta_schema"


def test_data_coverage_flags_late_inception_with_too_little_backtest(tmp_path):
    px = synth_prices()   # ends 2018-12-31: a late start leaves less than MIN_BACKTEST_YEARS
    px.loc[px.index < pd.Timestamp("2017-11-01"), "B"] = float("nan")
    _, checks, _ = run(tmp_path, make_market(px, 0.0), strategy_code(["A", "B"], "return {}", lookback=60))
    detail = checks["data_coverage"]["detail"]
    assert not checks["data_coverage"]["passed"] and "B is priced only from 2017-11-01" in detail
    assert "MIN_BACKTEST_YEARS" in detail


def test_data_coverage_accepts_late_start(tmp_path):
    px = synth_prices(end="2022-12-30")
    px.loc[px.index < pd.Timestamp("2018-06-01"), "B"] = float("nan")
    report, checks, _ = run(tmp_path, make_market(px, 0.0), strategy_code(["A", "B"], "return {}", lookback=60))
    assert report["passed"], report
    assert "late start 2018-08-2" in checks["data_coverage"]["detail"]   # 60 sessions + the lag after 2018-06-01
    assert checks["weights_sane"]["detail"].split(" decision dates ")[1].startswith("2018-08-2")


def test_data_coverage_flags_gaps(tmp_path):
    px = synth_prices()
    px.loc[pd.Timestamp("2018-05-01"):pd.Timestamp("2018-05-03"), "B"] = float("nan")
    _, checks, _ = run(tmp_path, make_market(px, 0.0), strategy_code(["A", "B"], "return {}", lookback=60))
    assert not checks["data_coverage"]["passed"] and "B: missing prices on 3 sessions" in checks["data_coverage"]["detail"]
