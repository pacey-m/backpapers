"""engine/reproduce.py: does our copy earn what its paper says, over the paper's own years?"""
import pandas as pd
import pytest
from helpers import strategy_code, synth_market, valid_meta, write_strategy

from engine import backtest as bt
from engine import config, data, loader, reproduce

FIGURES = {"sharpe": None, "annual_return": None, "annual_vol": None}


def meta(sid, first=2000, last=2010, **noted):
    m = valid_meta(sid, ["A", "B"])
    m["paper"] |= {"year": last + 1, "sample_start": first, "sample_end": last, "reported": FIGURES,
                   "noted": FIGURES | noted if noted else None}
    return m


def entry(tmp_path, sid, body="return {'A': 0.5, 'B': 0.5}", **kwargs):
    code = strategy_code(["A", "B"], body)
    return loader.load_entry(write_strategy(tmp_path / "strategies", sid, code, meta(sid, **kwargs)))


def fake_load(tickers, with_factors=True):
    """Prices of A, B and the market from wherever the engine's data starts."""
    return synth_market(sorted(t for t in tickers if t != "BTC-USD"), start=config.DATA_START, end="2026-12-01")


def test_the_papers_figure_is_its_sharpe_or_its_return_over_volatility():
    assert reproduce.claim(meta("x")) is None                                 # it states no result
    m = meta("x", sharpe=0.9)
    assert reproduce.claim(m)["sharpe"] == 0.9
    m["paper"]["reported"] = FIGURES | {"sharpe": 0.7}                        # checked by a person: goes first
    assert reproduce.claim(m)["sharpe"] == 0.7
    m["paper"]["sample_start"] = None
    assert reproduce.claim(m) is None                                         # unknown years
    said = FIGURES | {"annual_return": 0.08}
    assert reproduce.wanted_sharpe(said, 0.16) == 0.5
    assert reproduce.wanted_sharpe(said | {"annual_vol": 0.1}, 0.16) == pytest.approx(0.8)


@pytest.mark.parametrize("paper, ours, years, answer", [
    (1.0, 0.9, 16, "reproduced"), (1.0, 0.5, 16, "reproduced"), (1.0, 0.3, 16, "unclear"),
    (1.0, 0.2, 16, "not reproduced"), (1.0, -0.4, 16, "not reproduced"),
    (0.3, 0.2, 9, "unclear"),                                                 # more than half, but it may be luck
    (1.0, 0.1, 4, "unclear")])                                                # a short sample proves little
def test_the_judgement_allows_for_the_length_of_the_sample(paper, ours, years, answer):
    assert reproduce.judge(paper, ours, years) == answer


def test_a_copy_is_checked_over_the_papers_own_years(tmp_path):
    vault = tmp_path / "vault"
    good, bad = entry(tmp_path, "good", sharpe=0.5), entry(tmp_path, "bad", "return {'A': -0.5, 'B': -0.5}", sharpe=0.9)
    short = entry(tmp_path, "short", first=1950, last=1996, sharpe=0.5)
    entries = [good, bad, short, entry(tmp_path, "silent")]
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(reproduce.check_all, "__defaults__", (fake_load, 1))
        out = reproduce.run(vault, entries).set_index("id")
        assert list(out.index) == ["bad", "good", "short"]                    # nothing to compare "silent" with
        assert out.verdict.to_dict() == {"good": "reproduced", "bad": "not reproduced", "short": "not testable"}
        assert (out.start["good"], out.end["good"]) == ("2000-01-03", "2010-12-31") and out.years["good"] == 11
        assert "prices cover only 4.0 of the paper's years 1950-1996" in out.why["short"]
        # a second run checks nothing again, except what changed
        mp.setattr(reproduce, "check", lambda *a: pytest.fail("checked again"))
        assert reproduce.run(vault, entries).set_index("id").verdict.equals(out.verdict)
        assert reproduce.run(vault, [good]).id.tolist() == ["good"]           # gone from the library: gone here
        assert reproduce.key_of(good) != reproduce.key_of(entry(tmp_path, "good", sharpe=0.6))


def test_older_returns_stay_inside_the_check(tmp_path):
    before = {n: getattr(config, n) for n in ("DATA_START", "OOS_START", "VAULT_DIR", "CACHE_DIR")}
    with reproduce.older_prices(tmp_path):
        assert config.OOS_START < before["OOS_START"] and config.VAULT_DIR != before["VAULT_DIR"]
        assert data.store.vault() is None                                     # this vault has no status.json
    assert {n: getattr(config, n) for n in before} == before
    # everywhere else the engine still refuses returns from before 2018 (rule 1)
    cls = loader.load_strategy_class(entry(tmp_path, "x"))
    with pytest.raises(ValueError, match="must never be reported"):
        bt.run_backtest(cls(), synth_market(), oos_start="2017-01-03")
    for inside in (config.ROOT, config.ROOT / "results"):                     # and the answers are never public
        with pytest.raises(ValueError, match="private"):
            reproduce.run(inside, [])


def test_ten_years_of_prices_are_enough_for_any_paper(tmp_path):
    entries = [entry(tmp_path, "twelve", first=1926, last=2004, sharpe=0.5),        # 12 of 79 years
               entry(tmp_path, "nine", first=1926, last=2001, sharpe=0.5)]          # 9 of 76
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(reproduce.check_all, "__defaults__", (fake_load, 1))
        out = reproduce.run(tmp_path / "vault", entries).set_index("id")
    assert out.verdict["twelve"] == "reproduced" and out.years["twelve"] == pytest.approx(12, abs=0.1)
    assert out.verdict["nine"] == "not testable"


def test_what_cannot_be_run_says_why(tmp_path):
    e = entry(tmp_path, "broken", "raise ValueError('no such rule')", first=2018, last=2024, sharpe=1)
    row = reproduce.check(e, synth_market(end="2024-12-31"))
    assert row["verdict"] == "not testable" and "no such rule" in row["why"]


def test_a_paper_older_than_the_prices_is_not_run_at_all(tmp_path):
    e = entry(tmp_path, "old", "raise ValueError('it was run')", first=1960, last=2012, sharpe=1)
    row = reproduce.check(e, synth_market(end="2024-12-31"))
    assert row["verdict"] == "not testable" and "only 0.0 of the paper's years 1960-2012" in row["why"]


def test_the_market_is_taken_out():
    m = synth_market(["SPY", "X"]).prices.pct_change().dropna()
    rest = reproduce.without_market(2 * m["SPY"] + m["X"], m["SPY"])
    assert abs(rest.corr(m["SPY"])) < 1e-9 and rest.corr(m["X"]) > 0.95
    assert isinstance(rest, pd.Series)
