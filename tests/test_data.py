"""Building the market from closes: late, dead and unknown tickers, the cash rate, factors (engine/data.py)."""
import pandas as pd
import pytest

from engine import calendar as cal
from engine import config, data

T = pd.Timestamp


@pytest.fixture
def t_bills(monkeypatch):
    """The optional T-bill cash rate switched on (the tests below check it)."""
    monkeypatch.setattr(config, "RISK_FREE_TICKER", "^IRX")


def test_cash_earns_nothing_by_default():
    last = {"A": T("2018-06-29")}            # no T-bill series is needed (or downloaded)
    mkt = data.load_market(["A"], now_utc=T("2018-06-29 23:00", tz="UTC"), provider=fake_provider(last),
                           with_factors=False)
    assert (mkt.rf == 0.0).all() and len(mkt.rf) == len(mkt.prices)


def fake_provider(last_dates):
    def provider(ticker, start):
        idx = cal.sessions(start, last_dates[ticker])
        value = 2.0 if ticker == config.RISK_FREE_TICKER else 100.0
        return pd.Series(value, index=idx, name=ticker) * (1 + 0.001 * pd.Series(range(len(idx)), index=idx))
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


def test_cash_accrues_at_previous_sessions_yield(t_bills):
    # Yield rises every session; day d must earn the yield known at the close of d-1.
    last = {"A": T("2018-06-29"), config.RISK_FREE_TICKER: T("2018-06-29")}
    mkt = data.load_market(["A"], now_utc=T("2018-06-29 23:00", tz="UTC"), provider=fake_provider(last),
                           with_factors=False)
    irx = fake_provider(last)(config.RISK_FREE_TICKER, T(config.DATA_START)).reindex(mkt.rf.index)
    assert mkt.rf.iloc[1:].to_numpy() == pytest.approx((irx.shift(1) / 100 / 252).iloc[1:].to_numpy())
    assert mkt.rf.iloc[0] == pytest.approx(irx.iloc[0] / 100 / 252)


def test_a_failed_ticker_is_left_out_but_all_failing_raises(t_bills):
    last = {"A": T("2018-06-29"), config.RISK_FREE_TICKER: T("2018-06-29")}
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
