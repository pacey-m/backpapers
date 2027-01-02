"""Index universes (S&P 500 without survivorship bias): membership sources, prices, backtest, validation, ledger."""
import json

import numpy as np
import pandas as pd
import pytest

from engine import backtest as bt
from engine import calendar as cal
from engine import bars, config, download, ledger
from engine import universe as uni
from engine.data import make_market
from engine.interface import BaseStrategy
from engine.loader import discover
from engine.validate import check_interface, validate
from helpers import strategy_code, synth_market, valid_meta, write_strategy

T = pd.Timestamp

CURRENT = """
{| class="wikitable sortable" id="constituents"
|-
![[Ticker symbol|Symbol]]
! Security !! GICS Sector
|-
|| {{NyseSymbol|BBB}}
|| [[Bee Corp]]
|| Industrials
|-
|| {{NasdaqSymbol|DDD}}
|| [[Dee Inc.]]
|| Information Technology
|-
|| {{NyseSymbol|EEE}}
|| [[Eee]]
|| Energy
|-
|| {{NyseSymbol|BRK.B}} <!-- DO NOT CHANGE THIS TICKER TO BRK-B. -->
|| [[Berkshire Hathaway]]
|| Financials
|}
"""

CHANGES = """
{| class="wikitable sortable" id="changes"
|-
! data-sort-type="date" rowspan="2" | Effective Date
! colspan="2" | Added
! colspan="2" | Removed
|-
! Ticker || Security || Ticker || Security
|-
|June 1, 2018
|EEE
|[[Eee]]
|AAA
|[[Aaa Holdings]]
|[[Someone]] acquired Aaa.
|<ref>{{Cite web |title=A note |url=https://example.org}}</ref>
|-
|| February 1, 2018
|| DDD
|| [[Dee Inc.]]
|| CCC
|| [[Cee]]
|| Market capitalization changes.
|| <ref name=x/>
|-
|March 15, 2018
|
|
|ZZZ
|[[Zed]]
|Spin-off clean-up
|<ref name=":1" />
|}
"""

HISTORY = 'date,tickers\n2017-06-01,"AAA,BBB,CCC"\n2018-03-01,"AAA,BBB,DDD"\n'


# --------------------------------------------------------------------------- #
# membership
# --------------------------------------------------------------------------- #
def test_wikipedia_tables_are_parsed():
    assert uni.parse_current(CURRENT, min_members=1) == {"BBB", "DDD", "EEE", "BRK.B"}
    ch = uni.parse_changes(CHANGES)
    assert list(ch["date"]) == [T("2018-06-01"), T("2018-02-01"), T("2018-03-15")]
    assert list(ch["added"]) == ["EEE", "DDD", ""] and list(ch["removed"]) == ["AAA", "CCC", "ZZZ"]
    with pytest.raises(uni.UniverseError, match="layout"):
        uni.parse_current(CURRENT)                       # far fewer than 400 members: the page changed


def test_membership_combines_history_changes_and_todays_list():
    sessions = cal.sessions("2017-06-01", "2018-12-31")
    members, notes = uni.build_membership(uni.parse_history(HISTORY), uni.parse_changes(CHANGES),
                                          uni.parse_current(CURRENT, min_members=1), sessions)
    on = lambda d: set(members.columns[members.loc[d]])   # noqa: E731
    assert on("2017-06-01") == {"AAA", "BBB", "CCC"}
    assert on("2018-03-01") == {"AAA", "BBB", "DDD"}           # history row (the earlier changes are in it)
    # BRK.B is in today's list but never explained: it joins the session after the history ends
    assert on("2018-03-02") == {"AAA", "BBB", "DDD", "BRK.B"}
    assert on("2018-06-01") == {"BBB", "DDD", "EEE", "BRK.B"} == on("2018-12-31")
    assert "BRK.B" in notes[1] and "2018-03-02" in notes[1]


def _changes(*rows):
    return pd.DataFrame([{"date": T(d), "added": a, "removed": r} for d, a, r in rows], columns=["date", "added", "removed"])


def test_a_recent_change_wins_over_a_lagging_list_and_no_day_rewrites_earlier_rows():
    """2026-12-21: the dated changes had LNG for ARE, today's list (hand-edited) did not yet."""
    history = [(T("2018-06-01"), frozenset({"AAA", "ARE", "CCC"}))]
    changes = _changes(("2018-12-17", "LNG", "ARE"))
    lagging = {"AAA", "ARE", "CCC"}
    sessions = cal.sessions("2018-06-01", "2018-12-20")
    members, notes = uni.build_membership(history, changes, lagging, sessions)
    on = lambda d: set(members.columns[members.loc[d]])   # noqa: E731
    assert on("2018-12-14") == {"AAA", "ARE", "CCC"} and on("2018-12-20") == {"AAA", "LNG", "CCC"}
    assert not any("today's list" in n for n in notes)
    # each day's frame equals the next day's on the earlier rows (extensions rely on it)
    for k in range(len(sessions) - 8, len(sessions)):
        short, _ = uni.build_membership(history, changes, lagging, sessions[:k])
        assert short.equals(members.loc[short.index, short.columns]), sessions[k - 1]
    # the list already shows a change dated after the last session: not applied early
    updated = {"AAA", "LNG", "CCC"}
    early, _ = uni.build_membership(history, changes, updated, cal.sessions("2018-06-01", "2018-12-14"))
    assert set(early.columns[early.iloc[-1]]) == {"AAA", "ARE", "CCC"}
    # an old change the list still contradicts: the list wins from a fixed date after it
    old, notes = uni.build_membership(history, _changes(("2018-09-04", "LNG", "ARE")), lagging, sessions)
    assert set(old.columns[old.loc["2018-09-04"]]) == {"AAA", "LNG", "CCC"}
    assert set(old.columns[old.loc["2018-09-05"]]) == {"AAA", "ARE", "CCC"} and "2018-09-05" in notes[-1]


def fake_alpaca(log, stop=None):
    """A Fetch for Alpaca daily bars: price 10 + day number, every NYSE session from 2016; logs requests."""
    def fetch(path, params):
        log.append((params["symbols"], params.get("asof")))
        days = cal.sessions(config.UNIVERSE_DATA_START, params["end"][:10])
        out = {}
        for s in params["symbols"].split(","):
            last = (stop or {}).get(s)
            out[s] = [{"t": f"{d:%Y-%m-%d}T05:00:00Z", "c": 10.0 + k, "o": 10.0 + k, "h": 11.0 + k, "l": 9.0 + k, "v": 100} for k, d in enumerate(days)
                      if last is None or d <= T(last)]
        return {"bars": out, "next_page_token": None}
    return fetch


def test_prices_are_requested_as_of_the_last_membership_day(monkeypatch):
    root, now = config.CACHE_DIR, {}
    monkeypatch.setattr(uni, "fetch_source", lambda name, key: "x")
    monkeypatch.setattr(uni, "load_membership", lambda name, sessions, root: (now["members"], []))
    sessions = cal.sessions("2017-06-01", "2018-12-31")
    members = pd.DataFrame({"AAA": sessions < T("2018-06-01"), "BBB": True, "GONE": sessions < T("2017-07-01")},
                           index=sessions)
    now["members"], log = members, []
    fetch = fake_alpaca(log, stop={"AAA": "2018-06-15"})
    yahoo = lambda names, start: {t: pd.DataFrame({"close": s, "adj": s, "open": s, "high": s + 1, "low": s - 1, "volume": 5}) for t in names     # noqa: E731
                                  for s in [pd.Series(10.0, index=cal.sessions(start, "2019-01-31"))]}
    assert download.universe(root, "SP500", sessions[-1], fetch, yahoo) == []
    asof = {sym: a for syms, a in log for sym in syms.split(",")}
    assert asof["BBB"] is None and asof["AAA"] == "2018-05-31" and asof["GONE"] == "2017-06-30"
    data = uni.load("SP500", sessions, root)
    assert data.prices.loc["2018-06-15", "AAA"] > 0 and np.isnan(data.prices.loc["2018-06-18", "AAA"])   # delisted
    assert data.missing == [] and (data.base["BBB"] == data.prices["BBB"]).all()
    gone, now_in = bars.read(root, "sp500", "AAA"), bars.read(root, "sp500", "BBB")
    assert gone.index[-1] == T("2018-06-15") and gone["dollars"].iloc[0] == 1000.0 and now_in["high"].iloc[-1] == 1.1
    # same day again: only the current member is checked again
    n = len(log)
    download.universe(root, "SP500", sessions[-1], fetch, yahoo)
    assert {s for s, _ in log[n:]} == {"BBB"}
    # a later session: only the current member is updated
    later = cal.sessions("2017-06-01", "2019-01-31")
    now["members"] = members.reindex(later).fillna(False).astype(bool)
    now["members"]["BBB"] = True
    download.universe(root, "SP500", later[-1], fetch, yahoo)
    assert {s for s, _ in log[n:]} == {"BBB"}
    assert uni.load("SP500", later, root).prices["BBB"].notna().all()


# --------------------------------------------------------------------------- #
# backtest
# --------------------------------------------------------------------------- #
def make(universe, w, rebalance="M", lookback=20):
    class S(BaseStrategy):
        pass
    S.universe, S.rebalance, S.lookback = list(universe), rebalance, lookback
    S.weights = lambda self, prices, ctx: w(prices, ctx) if callable(w) else dict(w)
    return S()


def equal_weight(seen):
    def w(prices, ctx):
        seen[ctx.date] = list(prices.columns)
        stocks = [t for t in prices.columns if t.startswith("S")]
        return {t: 1.0 / len(stocks) for t in stocks}
    return w


def test_strategies_see_the_members_of_each_date():
    mkt = synth_market(("SP500",), start="2015-01-02", end="2018-08-31", seed=1)
    seen = {}
    res = bt.run_backtest(make(["SP500"], equal_weight(seen)), mkt)
    # March 30, 2018 was Good Friday: March's last session is the 29th
    feb, mar, may, jun = (seen[T(d)] for d in ("2018-02-28", "2018-03-29", "2018-05-31", "2018-06-29"))
    assert "S05" in feb and "S20" not in feb
    assert "S05" not in mar and "S20" in mar          # replaced on 2018-03-01
    assert "S07" not in may                           # delisted on 2018-04-30
    assert "S21" in jun and "S21" not in may          # joined on 2018-06-01
    assert len(mar) == 20
    # a stock that left the index is sold at the next execution
    assert res.holdings.loc["2018-03-29", "S05"] > 0 and res.holdings.loc["2018-04-02", "S05"] == 0


def test_a_delisted_holding_is_closed_at_its_last_price():
    mkt = synth_market(("SP500",), start="2015-01-02", end="2018-08-31", seed=1)
    res = bt.run_backtest(make(["SP500"], equal_weight({})), mkt, cost_bps=0.0)
    assert res.holdings.loc["2018-04-30", "S07"] > 0
    assert res.holdings.loc["2018-05-01", "S07"] == 0          # closed: its value is now cash
    # May 1 earns the other stocks' returns only (S07 contributes nothing)
    h = res.holdings.loc["2018-04-30"]
    r = mkt.universes["SP500"].prices.pct_change().loc["2018-05-01"]
    expected = float((h.drop("S07") * r.reindex(h.drop("S07").index)).sum())
    assert res.returns.loc["2018-05-01"] == pytest.approx(expected, rel=1e-9)
    assert np.isfinite(res.returns).all()


def test_an_order_for_a_stock_without_a_price_is_not_filled():
    mkt = synth_market(("SP500",), start="2015-01-02", end="2018-08-31", seed=1)
    # decided at the close of 2018-04-30 (S07's last day), executed 2018-05-01: no price, no fill
    res = bt.run_backtest(make(["SP500"], lambda p, c: {"S07": 0.5} if "S07" in p.columns else {}, "D"), mkt,
                          cost_bps=0.0)
    assert res.holdings.loc["2018-05-01", "S07"] == 0 and res.holdings.loc["2018-05-02"].sum() == 0


def test_weights_must_name_todays_members():
    mkt = synth_market(("SP500",), start="2015-01-02", end="2018-08-31", seed=1)
    with pytest.raises(bt.StrategyError, match="not in universe"):
        bt.run_backtest(make(["SP500"], {"S20": 1.0}), mkt)          # S20 joins only in March 2018


def test_plain_tickers_can_join_an_index_but_not_overlap_it():
    mkt = synth_market(("SP500", "SPY"), start="2015-01-02", end="2018-08-31", seed=1)
    seen = {}
    bt.run_backtest(make(["SP500", "SPY"], equal_weight(seen)), mkt)
    assert all("SPY" in cols for cols in seen.values())
    with pytest.raises(bt.StrategyError, match="members"):
        bt.run_backtest(make(["SP500", "S01"], {}), mkt)
    with pytest.raises(bt.StrategyError, match="no SP500 data"):
        bt.run_backtest(make(["SP500"], {}), synth_market(("SPY",), start="2015-01-02", end="2018-08-31"))


def test_lookback_must_fit_in_the_index_history():
    mkt = synth_market(("SP500",), start="2015-01-02", end="2018-08-31", seed=1)
    with pytest.raises(bt.StrategyError, match="SP500 is priced only from 2016-01-04"):
        bt.run_backtest(make(["SP500"], {}, lookback=600), mkt)
    seen = {}
    bt.run_backtest(make(["SP500"], equal_weight(seen), lookback=400), mkt)   # windows may start with NaN (S21)
    assert seen


# --------------------------------------------------------------------------- #
# validation and ledger
# --------------------------------------------------------------------------- #
CODE = ("stocks = [t for t in prices.columns]\n"
        "return {t: 1.0 / len(stocks) for t in stocks}")


def test_index_strategies_validate(tmp_path):
    mkt = synth_market(("SP500",), start="2015-01-02", end="2019-06-28", seed=2)
    write_strategy(tmp_path, "idx", strategy_code(["SP500"], CODE, lookback=60), valid_meta("idx", ["SP500"]))
    report_, cls = validate(discover(tmp_path)[0], mkt)
    assert report_["passed"], report_
    cov = next(c for c in report_["checks"] if c["name"] == "data_coverage")
    assert "SP500:" in cov["detail"] and "synthetic" in cov["detail"]
    # members without prices fail data_coverage
    data = mkt.universes["SP500"]
    data.prices.loc["2018-05-10":"2018-05-11", ["S01", "S02"]] = np.nan
    mkt._derived.clear()
    report_, _ = validate(discover(tmp_path)[0], mkt)
    cov = next(c for c in report_["checks"] if c["name"] == "data_coverage")
    assert not cov["passed"] and "of the index members have a price" in cov["detail"]


def test_index_universes_are_daily_only():
    cls = type("S", (BaseStrategy,), {"universe": ["SP500"], "rebalance": "I", "lookback": 5,
                                      "decision_times": ["close"], "weights": lambda self, p, c: {}})
    chk = check_interface(cls, {"rebalance": "I"})
    assert not chk["passed"] and "daily strategies" in chk["detail"]


def sliced(mkt, end):
    """The same synthetic market, cut at ``end`` (as on an earlier day)."""
    u = mkt.universes["SP500"]
    cut = uni.UniverseData(u.name, u.prices.loc[:end], u.members.loc[:end], [], u.counts.loc[:end], u.notes)
    return make_market(mkt.prices.loc[:end], universes={"SP500": cut})


def test_ledger_tracks_an_index_strategy(tmp_path):
    full = synth_market(("SP500",), start="2015-01-02", end="2018-08-31", seed=3)
    strat = make(["SP500"], equal_weight({}))
    early = sliced(full, "2018-02-20")
    reg = {}
    res_early = bt.run_backtest(strat, early)
    ledger.track_strategy(reg, "idx", "h1", strat, early, res_early, tmp_path)
    res = bt.run_backtest(strat, full)
    n, note = ledger.track_strategy(reg, "idx", "h1", strat, full, res, tmp_path)
    rows = ledger.read_rows(tmp_path, "idx")
    assert n == len(rows) > 100 and rows.index[0] == T("2018-02-21")
    w = {d: json.loads(x) for d, x in rows["weights"].items()}
    assert "S05" in w[T("2018-03-29")] and "S05" not in w[T("2018-04-02")]     # sold after leaving the index
    assert "S07" not in w[T("2018-05-01")]                                      # closed when delisted
    # the live rows match the backtest of the same code
    np.testing.assert_allclose(rows["ret"].astype(float).to_numpy(),
                               res.returns.loc[rows.index].to_numpy(), rtol=1e-9, atol=1e-12)


def test_a_fund_an_index_strategy_no_longer_trades_is_sold(tmp_path, monkeypatch):
    """Its price is loaded and it is sold by the next version's first decision (it used to stop the record)."""
    full = synth_market(("SP500", "SPY"), start="2015-01-02", end="2018-08-31", seed=3)
    hedged = make(["SP500", "SPY"], lambda p, ctx: {"SPY": -1.0, **{t: 0.1 for t in p.columns if t == "S01"}})
    plain = make(["SP500"], equal_weight({}))
    reg = {}
    for strat, code, end in [(hedged, "h1", "2018-02-20"), (hedged, "h1", "2018-03-20"),
                             (plain, "h2", "2018-03-22"), (plain, "h2", "2018-04-20")]:
        mkt = sliced(full, end)
        ledger.track_strategy(reg, "idx", code, strat, mkt, bt.run_backtest(strat, mkt), tmp_path)
    ledger.write_registry(reg, tmp_path)
    rows = ledger.read_rows(tmp_path, "idx")
    held = {v: [set(json.loads(x)) for x in g["weights"]] for v, g in rows.groupby("version")}
    assert all("SPY" in h for h in held[1]) and not any("SPY" in h for h in held[2])
    assert list(rows.index) == list(full.prices.loc["2018-02-21":"2018-04-20"].index)

    monkeypatch.setattr(ledger.uni, "stored_stocks", lambda *a: {"S01"})
    ledger.write_registry({"idx": reg["idx"]}, tmp_path)
    ledger.csv_path(tmp_path, "idx").write_text(
        ledger.csv_path(tmp_path, "idx").read_text().split("\n2018-03-23")[0] + "\n")
    assert ledger.held_tickers(tmp_path, index_ids={"idx"}) == ["SPY"]
    assert ledger.held_tickers(tmp_path) == ["S01", "SPY"]


def test_momentum_strategy_runs_on_a_synthetic_index():
    entry = next(e for e in discover() if e.id == "momentum-jegadeesh-1993")
    mkt = synth_market(("SP500",), start="2015-01-02", end="2019-06-28", seed=4)
    report_, cls = validate(entry, mkt)
    assert report_["passed"], report_
    res = bt.run_backtest(cls(), mkt)
    long_, short = res.holdings.clip(lower=0).sum(axis=1), res.holdings.clip(upper=0).sum(axis=1)
    assert long_.loc["2018-02-01":].max() < 0.6 and short.loc["2018-02-01":].min() > -0.6


def test_a_long_lookback_starts_an_index_strategy_later():
    mkt = synth_market(("SP500",), start="2015-01-02", end="2022-12-30", seed=1)
    seen = {}
    res = bt.run_backtest(make(["SP500"], equal_weight(seen), lookback=900), mkt)
    first = mkt.prices.index.get_loc(pd.Timestamp("2016-01-04"))
    assert res.returns.index[0] == mkt.prices.index[first + 900 + config.EXEC_LAG]
    assert min(seen) == mkt.prices.index[first + 899]
