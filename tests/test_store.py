"""The market data files (engine/store.py), what fills them (engine/download.py) and the daily
collection (engine/collect.py). No network: the sources are fakes."""
import json

import numpy as np
import pandas as pd
import pytest

from engine import calendar as cal
from engine import collect, config, data, download, store
from engine import intraday as intra
from helpers import strategy_code, valid_meta, write_rates, write_strategy

T = pd.Timestamp


def closes(n=300, seed=0, start="2018-01-02", drift=0.0003):
    idx = cal.sessions(start, "2026-12-01")[:n]
    r = np.random.default_rng(seed).normal(drift, 0.01, n)
    return pd.Series(100 * np.cumprod(1 + r), index=idx)


# --------------------------------------------------------------------------- #
# daily series: rows are written once
# --------------------------------------------------------------------------- #
def test_a_new_day_only_adds_a_row_even_when_a_dividend_rescales_history():
    full = closes()
    old, first = store.chain(None, full.iloc[:200])
    noise = 1 + np.random.default_rng(1).uniform(-1e-6, 1e-6, 201)          # Yahoo's last-digit noise
    fresh = full.iloc[:201] * noise
    fresh.iloc[:200] *= 0.99                                                # a 1% dividend on the new day
    new, first = store.chain(old, fresh)
    assert first is None and len(new) == 201
    pd.testing.assert_series_equal(new.iloc[:200], old)                     # to the last bit
    assert new.iloc[200] / new.iloc[199] == pytest.approx(fresh.iloc[200] / fresh.iloc[199], rel=1e-12)


def test_a_corrected_day_replaces_the_rows_from_there():
    full = closes()
    old, _ = store.chain(None, full.iloc[:200])
    fresh = full.iloc[:203].copy()
    fresh.iloc[:150] *= 0.995                                               # a dividend posted late: day 150's return changes
    new, first = store.chain(old, fresh)
    assert first == full.index[150] and len(new) == 203
    assert (new.iloc[:150] == old.iloc[:150]).all()
    assert new.iloc[150] / new.iloc[149] == pytest.approx(fresh.iloc[150] / fresh.iloc[149], rel=1e-12)


def test_a_missing_day_is_filled_in_and_an_unrelated_series_is_refused():
    full = closes()
    new, first = store.chain(full.iloc[:200].drop(full.index[120]), full.iloc[:200])
    assert first == full.index[120] and len(new) == 200
    old = full.iloc[:50]
    assert store.chain(old, full.iloc[100:])[0] is old                     # nothing in common: cannot be chained


def test_cent_rounding_does_not_count_as_a_correction():
    full = closes(drift=0) * 0.1                                            # about $10: a cent is 0.1%
    old, _ = store.chain(None, full.iloc[:200].round(2))
    fresh = (full.iloc[:201] * 0.98).round(2)
    assert store.chain(old, fresh)[1] is not None
    assert store.chain(old, fresh, tick=0.01)[1] is None


def test_noise_never_rewrites_the_past():
    """Rounding left in the first row plus the noise of a download is no correction; a hundredth of a percent is."""
    full = pd.Series(np.linspace(100.0, 150.0, 200), index=pd.bdate_range("2020-01-01", periods=200))
    old = full.copy()
    old.iloc[0] *= 1 + 1e-5
    noise = 1 + 1.5e-6 * np.where(np.arange(200) % 2, 1.0, -1.0)
    new, first = store.chain(old.iloc[:-1], full * noise)
    assert first is None and new.iloc[:-1].equals(old.iloc[:-1]) and len(new) == 200
    fixed = full.copy()
    fixed.iloc[100:] *= 1.0001
    assert store.chain(old.iloc[:-1], fixed)[1] == full.index[100]


def test_yields_that_touch_zero_are_stored_as_they_are():
    s = pd.Series([0.1, 0.0, -0.1, 0.05], index=cal.sessions("2021-01-04", "2021-01-07"))
    new, first = store.chain(s.iloc[:2], s)
    assert first is None and new.tolist() == s.tolist()
    rows, _ = store.merge_daily(None, s, s, s.index[-1])
    assert store.scale(rows) == 1.0


def test_a_suspicious_jump_waits_until_it_is_confirmed():
    full = closes(210)
    rows, _ = store.merge_daily(None, full.iloc[:200], full.iloc[:200], full.index[199])
    split = full.copy()
    split.iloc[200:] /= 4                                                   # a split the history doesn't have yet
    waiting, note = store.merge_daily(rows, split, split.iloc[:202], full.index[201])
    assert len(waiting) == 200 and "waiting" in note
    fixed, note = store.merge_daily(rows, split, full.iloc[:203] / 4, full.index[202])    # the source applied it
    assert len(fixed) == 203 and note is None and fixed["index"].pct_change().abs().max() < 0.1
    real, _ = store.merge_daily(rows, split, split.iloc[:206], full.index[205])
    assert len(real) == 206                                                 # still there days later: it is real
    index_level, _ = store.merge_daily(rows, split, split.iloc[:202], full.index[201], splits=False)
    assert len(index_level) == 202                                          # an index has no splits


def test_a_download_with_little_history_never_replaces_a_long_one():
    full = closes()
    rows, _ = store.merge_daily(None, full, full, full.index[-1])
    broken = pd.concat([full.iloc[:3], full.iloc[-5:]]) * 2
    kept, note = store.merge_daily(rows, broken, broken, full.index[-1])
    assert kept is rows and "kept the stored rows" in note


def test_daily_files_round_trip(tmp_path):
    full = closes(50)
    rows, _ = store.merge_daily(None, full * 1.1, full, full.index[-1])
    store.write_csv(store.daily_path(tmp_path, "nyse", "^VIX"), rows)
    back = store.read_daily(tmp_path, "nyse", "^VIX")
    pd.testing.assert_frame_equal(back, rows, rtol=1e-9, check_index_type=False, check_freq=False)
    assert store.adjusted(back).iloc[-1] == pytest.approx(full.iloc[-1] * 1.1)
    store.write_csv(tmp_path / "again.csv", back)
    assert (tmp_path / "again.csv").read_bytes() == store.daily_path(tmp_path, "nyse", "^VIX").read_bytes()
    assert store.safe("CON") == "CON_" and store.read_daily(tmp_path, "nyse", "NOPE") is None


# --------------------------------------------------------------------------- #
# minute bars
# --------------------------------------------------------------------------- #
def bars(day, n=5, px=100.0, step=0.01, vol=100.0):
    idx = pd.date_range(T(day) + pd.Timedelta(hours=9, minutes=31), periods=n, freq="min", name="time")
    c = np.round(px + step * np.arange(n), 4)
    return pd.DataFrame({"open": c - step, "high": c + 2 * step, "low": c - 3 * step, "close": c, "volume": vol}, index=idx).round(4)


@pytest.mark.parametrize("step, vol", [(0.01, 100.0), (0.0001, 0.12345678), (1 / 3, 1.5)])
def test_bars_are_stored_exactly(tmp_path, step, vol):
    b = bars("2018-01-02", 50, step=step, vol=vol)
    if step == 1 / 3:
        b = b / 7                                                           # not a whole number of any small step
    store.write_bars(tmp_path / "x.parquet", b)
    pd.testing.assert_frame_equal(store.read_bars(tmp_path / "x.parquet"), b, check_exact=True, check_freq=False,
                                  check_index_type=False)
    store.write_bars(tmp_path / "none.parquet", b.iloc[:0])
    assert len(store.read_bars(tmp_path / "none.parquet")) == 0


def test_day_files_become_month_files(tmp_path):
    a, b, c = bars("2018-01-30"), bars("2018-01-31", px=50), bars("2018-02-01")
    store.add_minutes(tmp_path, "stocks", {"A": a}, T("2018-01-30"), by_day=False)          # history
    store.add_minutes(tmp_path, "stocks", {"A": b, "B": b * 2}, T("2018-01-31"), by_day=True)
    store.add_minutes(tmp_path, "stocks", {"A": c, "B": c.iloc[:0]}, T("2018-02-01"), by_day=True)
    before = store.read_minutes(tmp_path, "stocks", "A")
    assert len(before) == 15 and store.minute_state(tmp_path, "stocks")["B"] == T("2018-02-01")
    assert store.close_months(tmp_path, "stocks", T("2018-02-01")) == 1
    folder = tmp_path / "minute" / "stocks"
    assert sorted(p.name for p in (folder / "days").iterdir()) == ["2018-02-01.parquet"]
    assert [p.name for p in (folder / "B").iterdir()] == ["2018-01.parquet"]
    pd.testing.assert_frame_equal(store.read_minutes(tmp_path, "stocks", "A"), before)
    assert store.close_months(tmp_path, "stocks", T("2018-02-02")) == 0


# --------------------------------------------------------------------------- #
# downloads
# --------------------------------------------------------------------------- #
def yahoo(series, log=None):
    def fetch(tickers, start):
        if log is not None:
            log.append(list(tickers))
        return {t: pd.DataFrame({"close": series[t], "adj": series[t]}) for t in tickers if t in series}
    return fetch


def test_daily_download_updates_what_it_can(tmp_path):
    a, b = closes(100), closes(100, 1)
    end = a.index[79]
    assert download.daily(tmp_path, "nyse", ["A", "B"], end, yahoo({"A": a, "B": b})) == []
    assert store.read_daily(tmp_path, "nyse", "A").index[-1] == end                # nothing after the last session
    before = store.daily_path(tmp_path, "nyse", "B").read_bytes()
    problems = download.daily(tmp_path, "nyse", ["A", "B", "C"], a.index[80], yahoo({"A": a}))
    assert len(problems) == 2 and problems[0].startswith("B")
    assert len(store.read_daily(tmp_path, "nyse", "A")) == 81
    assert store.daily_path(tmp_path, "nyse", "B").read_bytes() == before


# --------------------------------------------------------------------------- #
# the second source: payouts Yahoo missed
# --------------------------------------------------------------------------- #
def two_sources(yahoo_paid, alpaca_paid, moves=None, n=300):
    """(Yahoo closes, adjusted, Alpaca closes, adjusted) of a stock at about $100, with {row: payout (a
    fraction of the price)} as each source has them and ``moves`` {row: that day's traded return}."""
    r = np.random.default_rng(5).normal(0.0003, 0.01, n)
    for k, x in (moves or {}).items():
        r[k] = x
    idx = cal.sessions("2018-01-02", "2026-12-01")[:n]
    close = pd.Series(100 * np.cumprod(1 + r), index=idx)

    def adjusted(paid):
        gain = np.ones(n)
        for k, x in paid.items():
            gain[k] = 1 + x
        total = close * np.cumprod(gain)
        return total * close.iloc[-1] / total.iloc[-1]
    return close, adjusted(yahoo_paid), close.round(2), adjusted(alpaca_paid).round(2)


def daily_returns(s):
    return s.pct_change()


def test_a_payout_yahoo_missed_is_added_and_only_that_day_changes():
    close, adj, raw, full = two_sources({}, {150: 0.02})
    fixed = download.with_missed_payouts(close, adj, raw, full)
    gain = daily_returns(fixed) - daily_returns(adj)
    assert gain.iloc[150] == pytest.approx(0.02, abs=5e-4)
    assert gain.drop(gain.index[150]).abs().max() < 1e-12


@pytest.mark.parametrize("yahoo_paid, alpaca_paid", [
    ({150: 0.02}, {150: 0.04}),                  # Alpaca counts a payout twice
    ({140: 0.02}, {140: 0.02, 150: 0.02}),       # or again a few days later
    ({150: 0.02}, {}),                           # or lacks one
])
def test_a_payout_only_alpaca_doubts_changes_nothing(yahoo_paid, alpaca_paid):
    close, adj, raw, full = two_sources(yahoo_paid, alpaca_paid)
    pd.testing.assert_series_equal(download.with_missed_payouts(close, adj, raw, full), adj)


def test_a_large_payout_counts_if_the_price_fell_by_it():
    close, adj, raw, full = two_sources({130: 0.01}, {130: 0.01, 150: 0.6}, moves={150: -0.38})       # a spin-off
    fixed = download.with_missed_payouts(close, adj, raw, full)
    assert daily_returns(fixed).iloc[150] == pytest.approx(0.62 * 1.6 - 1, abs=1e-3)
    close, adj, raw, full = two_sources({130: 0.01}, {130: 0.01, 150: 0.6})                           # the price did not move
    pd.testing.assert_series_equal(download.with_missed_payouts(close, adj, raw, full), adj)


def test_without_the_second_source_old_corrections_stay(tmp_path):
    close, adj, raw, full = two_sources({}, {150: 0.02})
    fetch = lambda names, start: {"A": pd.DataFrame({"close": close, "adj": adj})}      # noqa: E731

    def check(path, params):
        s = raw if params["adjustment"] == "raw" else full
        return {"bars": {"A": [{"t": f"{d:%Y-%m-%d}T05:00:00Z", "c": x} for d, x in s.items()]}, "next_page_token": None}

    def down(path, params):
        from engine import alpaca
        raise alpaca.AlpacaError("no answer")

    assert download.daily(tmp_path, "nyse", ["A"], close.index[-2], fetch, check) == []
    before = store.read_daily(tmp_path, "nyse", "A")
    assert daily_returns(before["index"]).iloc[150] - daily_returns(adj).iloc[150] == pytest.approx(0.02, abs=5e-4)
    problems = download.daily(tmp_path, "nyse", ["A"], close.index[-1], fetch, down)
    after = store.read_daily(tmp_path, "nyse", "A")
    assert "no answer" in problems[0] and len(after) == len(before) + 1
    pd.testing.assert_frame_equal(after.iloc[:-1], before)


def test_a_stock_that_split_up_ends_at_its_last_good_price():
    close, _, raw, full = two_sources({}, {})
    asof = f"{close.index[200]:%Y-%m-%d}"
    broken = full.copy()
    broken.iloc[220:] *= 0.5                                                # the ticker now means another company
    assert download._until_renamed(raw, broken, asof).index[-1] == close.index[219]
    assert download._until_renamed(raw, full, asof) is full


# --------------------------------------------------------------------------- #
# bid-ask spreads
# --------------------------------------------------------------------------- #
def test_spreads_are_measured_once_and_kept(tmp_path):
    asked = []

    def quotes(path, params):
        asked.append(params["symbols"])
        k = len(asked) % 2                                                  # half spreads of 2 and 4 bps in turn
        q = {"bp": 100 - 0.02 * (1 + k), "ap": 100 + 0.02 * (1 + k), "t": params["start"]}
        return {"quotes": {"A": [q] * 5}, "next_page_token": None}

    assert download.spreads(tmp_path, ["A", "NONE", "^VIX"], quotes) == []
    found = store.read_spreads(tmp_path)
    assert set(found) == {"A", "NONE"} and found["A"] == pytest.approx(3.0, rel=0.01) and np.isnan(found["NONE"])
    n = len(asked)
    download.spreads(tmp_path, ["A", "NONE"], quotes)
    assert len(asked) == n                                                  # one without quotes is not asked for again
    store.add_spreads(tmp_path, {"A": (9.0, 8), "NA": (1.0, 8)})
    again = store.read_spreads(tmp_path)
    assert again["A"] == found["A"] and again["NA"] == 1.0


def alpaca_fake(tickers, log=None, silent=()):
    """Minute and daily bars for ``tickers``: two regular minutes a session; none on the days in ``silent``."""
    from engine import alpaca

    def fetch(path, params):
        if log is not None:
            log.append(dict(params))
        syms = [s for s in params["symbols"].split(",") if s in tickers]
        lo, hi = T(params["start"]).tz_convert(None), T(params["end"]).tz_convert(None)
        sess = alpaca.session_times(lo.normalize(), hi.normalize())
        out = {}
        for s in syms:
            if params["timeframe"] == "1Day":
                k = {"raw": 1.0, "split": 0.5, "all": 0.45}[params["adjustment"]]
                out[s] = [{"t": f"{d:%Y-%m-%d}T05:00:00Z", "c": 100.0 * k} for d in sess.index]
            else:
                utc = sess["open"].dt.tz_localize(alpaca.ET).dt.tz_convert("UTC")
                out[s] = [{"t": f"{o + pd.Timedelta(minutes=k):%Y-%m-%dT%H:%M:%SZ}", "o": 1.0, "h": 1.1, "l": 0.9, "c": 1.0, "v": 10}
                          for d, o in utc.items() if f"{d:%Y-%m-%d}" not in silent for k in range(2)]
        return {"bars": out, "next_page_token": None}
    return fetch


@pytest.fixture
def from_2017(monkeypatch):
    monkeypatch.setattr(config, "INTRADAY_DATA_START", "2017-11-01")


def test_minute_download_asks_for_each_day_once(tmp_path, from_2017):
    log = []
    fetch = alpaca_fake({"A", "B"}, log)
    assert download.minutes(tmp_path, "stocks", ["A"], T("2018-01-10"), fetch, by_day=True) == []
    folder = tmp_path / "minute" / "stocks"
    assert sorted(p.name for p in (folder / "A").glob("*.parquet")) == ["2017-11.parquet", "2017-12.parquet"]
    assert len(list((folder / "days").iterdir())) == 7                              # January so far
    n = len(log)
    assert download.minutes(tmp_path, "stocks", ["A"], T("2018-01-10"), fetch, by_day=True) == [] and len(log) == n
    assert download.minutes(tmp_path, "stocks", ["A", "B"], T("2018-01-11"), fetch, by_day=True) == []
    asked = [p for p in log[n:] if p["timeframe"] == "1Min" and p["symbols"] == "A"]
    assert len(asked) == 1 and asked[0]["start"].startswith("2018-01-11")           # A: only the new day
    a, b = (store.read_minutes(tmp_path, "stocks", t) for t in "AB")
    assert len(a) == 2 * len(cal.sessions("2017-11-01", "2018-01-11")) and a.index.equals(b.index)
    px, vol = intra.price_factors(store.read_daily_factors(tmp_path, "A"), cal.sessions("2018-01-02", "2018-01-11"))
    assert (px == 1).all() and (vol == 1).all()                                     # constant ratio: 1 on the last day


def test_a_day_without_bars_is_asked_for_again(tmp_path, from_2017):
    download.minutes(tmp_path, "stocks", ["A"], T("2018-01-09"), alpaca_fake({"A"}), by_day=True)
    late = alpaca_fake({"A"}, silent={"2018-01-10"})
    problems = download.minutes(tmp_path, "stocks", ["A"], T("2018-01-10"), late, by_day=True)
    assert "no minute bars yet for 2018-01-10" in problems[0]
    assert store.minute_state(tmp_path, "stocks")["A"] == T("2018-01-09")
    assert download.minutes(tmp_path, "stocks", ["A"], T("2018-01-11"), alpaca_fake({"A"}), by_day=True) == []
    assert len(store.read_minutes(tmp_path, "stocks", "A").loc["2018-01-10"]) == 2


def test_a_failed_piece_of_history_leaves_no_hole(tmp_path, from_2017, monkeypatch):
    good = alpaca_fake({"A"})
    monkeypatch.setattr(config, "INTRADAY_DATA_START", "2016-11-01")

    def flaky(path, params):
        if params["timeframe"] == "1Min" and params["start"].startswith("2017"):
            raise RuntimeError("down")
        return good(path, params)

    problems = download.minutes(tmp_path, "stocks", ["A"], T("2018-01-10"), flaky, by_day=True)
    assert any("down" in p for p in problems)
    assert store.minute_state(tmp_path, "stocks")["A"] == T("2016-12-31")
    assert not store.has_minutes(tmp_path, "stocks", "A", T("2018-01-10"))          # not used while incomplete
    assert download.minutes(tmp_path, "stocks", ["A"], T("2018-01-10"), good, by_day=True) == []
    assert len(store.read_minutes(tmp_path, "stocks", "A")) == 2 * len(cal.sessions("2016-11-01", "2018-01-10"))
    assert store.has_minutes(tmp_path, "stocks", "A", T("2018-01-10"))


def test_one_ticker_alpaca_refuses_does_not_spoil_the_others(tmp_path, from_2017):
    """Asked for "BRK-B", Alpaca refused the whole batch: seven stocks got minute bars but no daily closes (2026-12-29)."""
    fake = alpaca_fake({"A", "BRK.B"})

    def strict(path, params):
        for s in params["symbols"].split(","):
            if not s.replace(".", "").isalpha():
                raise alpaca.AlpacaError(f"HTTP 400 invalid symbol: {s}")
        return fake(path, params)

    end = T("2018-01-10")
    problems = download.minutes(tmp_path, "stocks", ["A", "BRK-B", "^GSPC"], end, strict, by_day=True)
    assert problems == ["^GSPC: not a US stock or ETF"]
    assert all(store.has_minutes(tmp_path, "stocks", t, end) for t in ("A", "BRK-B"))
    store.factors_path(tmp_path, "A").unlink()                                      # bars without their closes:
    assert not store.has_minutes(tmp_path, "stocks", "A", end)                      # not complete, so asked for again
    assert download.minutes(tmp_path, "stocks", ["A"], end, strict, by_day=True) == []
    assert store.has_minutes(tmp_path, "stocks", "A", end)


def test_an_unknown_ticker_is_reported_and_forgotten(tmp_path, from_2017):
    problems = download.minutes(tmp_path, "stocks", ["NOPE"], T("2018-01-10"), alpaca_fake({"A"}), by_day=True)
    assert any("check the ticker" in p for p in problems)
    assert store.minute_state(tmp_path, "stocks") == {}


# --------------------------------------------------------------------------- #
# the vault and the local folder
# --------------------------------------------------------------------------- #
@pytest.fixture
def vault(tmp_path, monkeypatch):
    """A vault holding A and SPY through 2018-06-28, and an empty local folder."""
    monkeypatch.setattr(config, "VAULT_DIR", tmp_path / "vault")
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path / "cache")
    monkeypatch.setattr(config, "DATA_START", "2018-01-02")
    monkeypatch.setattr(data, "_ASKED", set())
    root = tmp_path / "vault" / "data"
    series = {t: closes(400, k) for k, t in enumerate(["A", "SPY", "NEW"])}
    download.daily(root, "nyse", ["A", "SPY"], T("2018-06-28"), yahoo(series))
    write_rates(root)
    store.write_json(root / "status.json", {"through": {"nyse": "2018-06-28"}})
    return root, series


def test_backtests_read_the_vault_and_download_only_what_it_lacks(vault, monkeypatch):
    root, series = vault
    asked = []
    monkeypatch.setattr("engine.yahoo.fetch", yahoo(series, asked))
    now = T("2018-06-29 23:00", tz="UTC")
    mkt = data.load_market(["A", "SPY"], now_utc=now, with_factors=False)
    assert asked == [] and mkt.end == T("2018-06-28") and mkt.clock_end == T("2018-06-29")
    pd.testing.assert_series_equal(mkt.prices["A"], series["A"].loc[:"2018-06-28"], rtol=1e-9, check_names=False,
                                   check_freq=False, check_index_type=False)
    mkt = data.load_market(["A", "NEW"], now_utc=now, with_factors=False)
    assert asked == [["NEW"]] and list(mkt.prices.columns) == ["A", "NEW"] and not mkt.prices.isna().any().any()
    data.load_market(["A", "NEW"], now_utc=now, with_factors=False)
    assert len(asked) == 1                                                          # now in the local folder


def test_an_unchanged_past_gives_an_identical_base_after_a_dividend(vault):
    root, series = vault
    now = T("2018-07-02 23:00", tz="UTC")
    one = data.load_market(["A", "SPY"], now_utc=now, with_factors=False)
    after = {t: s * np.where(s.index < T("2018-06-29"), 0.97, 1.0) for t, s in series.items()}   # ex-dividend 06-29
    download.daily(root, "nyse", ["A", "SPY"], T("2018-06-29"), yahoo(after))
    store.write_json(root / "status.json", {"through": {"nyse": "2018-06-29"}})
    two = data.load_market(["A", "SPY"], now_utc=now, with_factors=False)
    assert two.end == T("2018-06-29")
    assert (two.base.loc[:"2018-06-28"] == one.base).all().all()
    np.testing.assert_allclose(two.prices["A"], after["A"].loc[:"2018-06-29"], rtol=1e-9)


# --------------------------------------------------------------------------- #
# the daily collection
# --------------------------------------------------------------------------- #
def test_needs_come_from_the_strategies_and_the_ledger(tmp_path, monkeypatch):
    monkeypatch.setattr(collect.uni, "stored_stocks", lambda *a: {"AAPL"})
    for sid, tickers, reb in (("a", ["QQQ", "TLT"], "M"), ("b", ["BTC-USD"], "I"), ("c", ["SP500"], "M"), ("d", ["GLD"], "I")):
        write_strategy(tmp_path / "s", sid, strategy_code(tickers, "return {}", reb), valid_meta(sid, tickers, reb))
    led = tmp_path / "ledger"
    led.mkdir()
    (led / "registry.json").write_text(json.dumps({"a": {}, "c": {}}))
    head = "date,version,ret,cost,nav,weights\n"
    (led / "a.csv").write_text(head + '2026-12-01,1,0,0,1,"{""IEF"":1.0}"\n')
    (led / "c.csv").write_text(head + '2026-12-01,1,0,0,1,"{""AAPL"":1.0,""EWA"":-0.5}"\n')
    runs = tmp_path / "runs.jsonl"
    runs.write_text("".join(json.dumps(r) + "\n" for r in (
        {"key": "p1", "outcome": "deferred", "needs": ["XLE"]},
        {"key": "p2", "outcome": "deferred", "needs": ["XLF"]}, {"key": "p2", "outcome": "published"})))
    need = collect.needs(loader_entries(tmp_path / "s"), led, runs)
    # EWA: an index strategy still holds it; XLE: a paper waits for its minute history; XLF: that paper is done
    assert need["nyse"] == {"QQQ", "TLT", "GLD", "IEF", "EWA", "SPY", "XLE"} and need["crypto"] == {"BTC-USD"}
    assert need["index"] == {"SP500"} and not need["futures"]
    assert need["minutes"] == {"BTC-USD", "GLD", "XLE"}


def test_a_run_is_due_while_minute_history_is_missing(tmp_path, from_2017):
    now = T("2018-01-10 23:00", tz="UTC")
    ends = {n: f"{cal.last_completed_session(now, n):%Y-%m-%d}" for n in ("nyse", "crypto", "forex")}
    store.write_json(tmp_path / "status.json", {"through": ends})
    assert not collect.is_due(tmp_path, now) and collect.is_due(tmp_path, now, {"A"})
    download.minutes(tmp_path, "stocks", ["A"], T("2018-01-10"), alpaca_fake({"A"}), by_day=True)
    assert not collect.is_due(tmp_path, now, {"A"})


def loader_entries(folder):
    from engine import loader
    return loader.discover(folder)


def test_the_status_waits_for_nearly_all_tickers(tmp_path):
    full = closes(400)
    end = T("2018-06-29")
    names = [f"T{k}" for k in range(19)]
    download.daily(tmp_path, "nyse", ["SPY", *names, "LATE", "DEAD"], T("2018-06-28"),
                   yahoo({t: full for t in ["SPY", *names, "LATE"]} | {"DEAD": full.loc[:"2018-03-01"]}))
    live = {"SPY", *names, "LATE", "DEAD"}
    download.daily(tmp_path, "nyse", ["SPY", *names[:5]], end, yahoo({t: full for t in ["SPY", *names]}))
    assert collect.complete_through(tmp_path, "nyse", live, end) == T("2018-06-28")      # most are still missing
    download.daily(tmp_path, "nyse", names, end, yahoo({t: full for t in names}))
    assert collect.complete_through(tmp_path, "nyse", live, end) == end                  # one late, one dead ticker
    need = {"nyse": live, "crypto": {"BTC-USD"}}
    behind = collect.write_status(tmp_path, need, T("2018-07-02 15:00", tz="UTC"))
    assert behind["nyse"] == 0 and behind["crypto"] == 999
    assert store.read_json(tmp_path / "status.json")["through"] == {"nyse": "2018-06-29"}


def test_the_status_says_when_the_accounts_were_last_up_to_date(tmp_path, monkeypatch):
    need = {"nyse": {"SPY"}, "crypto": {"BTC-USD"}, "forex": set(), "minutes": set(), "index": set()}
    found = []
    monkeypatch.setattr(collect.accounts, "collect", lambda *a: found)
    status = lambda: store.read_json(tmp_path / "status.json").get("accounts")
    collect.collect(tmp_path, ("accounts",), need=need)
    first = status()
    assert first
    monkeypatch.setattr(collect.time, "strftime", lambda *a: "later")
    found += ["no answer"] * (collect.MAX_ACCOUNT_PROBLEMS + 1)
    collect.collect(tmp_path, ("accounts",), need=need)
    assert status() == first                                  # most companies did not answer: still the old date
    collect.collect(tmp_path, (), need=need)
    assert status() == first
    found.clear()
    collect.collect(tmp_path, ("accounts",), need=need)
    assert status() == "later"
