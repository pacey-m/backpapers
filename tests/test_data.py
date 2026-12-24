"""Building the market from closes: late, dead and unknown tickers, the cash rate, factors (engine/data.py)."""
import numpy as np
import pandas as pd
import pytest

from engine import calendar as cal
from engine import config, data, forex, store
from helpers import write_rates

T = pd.Timestamp


def fake_provider(last_dates):
    def provider(ticker, start):
        idx = cal.sessions(start, last_dates[ticker])
        return pd.Series(100.0, index=idx, name=ticker) * (1 + 0.001 * pd.Series(range(len(idx)), index=idx))
    return provider


def test_a_late_ticker_holds_back_only_its_own_strategies():
    now = T("2022-06-30 23:00", tz="UTC")
    last = {"A": T("2022-06-30"), "LATE": T("2022-06-28"), "DEAD": T("2022-03-01")}
    mkt = data.load_market(list(last), now_utc=now, provider=fake_provider(last), with_factors=False)
    assert mkt.end == T("2022-06-30") and mkt.for_universe(["A"]).end == T("2022-06-30")
    late = mkt.for_universe(["A", "LATE"])                  # ends at LATE's last real close: no fake 0% day
    assert late.end == T("2022-06-28") == late.prices.index[-1] == late.rf.index[-1] == late.cal.index[-1]
    assert not late.prices[["A", "LATE"]].isna().any().any() and late.clock_end == T("2022-06-30")
    dead = mkt.for_universe(["A", "DEAD"])                  # not late but gone: validation reports it
    assert dead.end == T("2022-06-30") and dead.prices["DEAD"].isna().iloc[-1]


def test_the_cash_rate_is_the_fed_funds_rate_of_the_day_before():
    write_rates(config.CACHE_DIR)
    path = config.CACHE_DIR / forex.RATES_FILE
    rates = store.read_csv(path)
    rates["USD"] = np.where(rates.index < T("2018-06-13"), 1.75, 2.0)          # the Fed's decision of 2018-06-13
    store.write_csv(path, rates)
    cash = forex.cash_rate(cal.sessions("2018-06-01", "2018-06-29"))
    assert cash.loc["2018-06-13"] == pytest.approx(0.0175) and cash.loc["2018-06-14"] == pytest.approx(0.02)


def test_without_interest_rates_nothing_is_backtested(monkeypatch):
    """Never free borrowing: a real market needs the cash rate."""
    monkeypatch.setattr(data, "_ASKED", {("forex", ""), ("nyse", "A"), ("spread", "A")})
    with pytest.raises(forex.ForexError):
        data.load_market(["A"], now_utc=T("2018-06-29 23:00", tz="UTC"), with_factors=False)


def test_a_failed_ticker_is_left_out_but_all_failing_raises():
    last = {"A": T("2018-06-29")}
    good = fake_provider(last)

    def provider(ticker, start):
        if ticker == "ZZZQX":
            raise RuntimeError("empty response")
        return good(ticker, start)

    now = T("2018-06-29 23:00", tz="UTC")
    mkt = data.load_market(["A", "ZZZQX"], now_utc=now, provider=provider, with_factors=False)
    assert list(mkt.prices.columns) == ["A"] and mkt.end == T("2018-06-29")
    with pytest.raises(RuntimeError, match="any ticker"):
        data.load_market(["ZZZQX"], now_utc=now, provider=provider, with_factors=False)


def test_an_unfinished_session_is_never_used():
    # At 15:00 UTC on 2018-06-29 the session is not complete, but the provider already has its (partial) bar.
    last = {"A": T("2018-06-29")}
    mkt = data.load_market(["A"], now_utc=T("2018-06-29 15:00", tz="UTC"), provider=fake_provider(last),
                           with_factors=False)
    assert mkt.end == T("2018-06-28") == mkt.prices.index[-1]


def test_parse_french_csv():
    text = ("This file was created by ...\n\n"
            ",Mkt-RF,SMB,HML,RMW,CMA,RF\n"
            "20180102,   0.85,  -0.10,  -0.20,   0.05,  -0.01,   0.01\n"
            "20180103,  -0.50,   0.00,   0.10,   0.00,   0.02,   0.01\n"
            "\nCopyright 2026 Eugene F. Fama and Kenneth R. French\n")
    df = data.parse_french_csv(text)
    assert list(df.columns) == ["Mkt-RF", "SMB", "HML", "RMW", "CMA", "RF"]
    assert df.loc[T("2018-01-02"), "Mkt-RF"] == pytest.approx(0.0085)
    assert len(df) == 2
