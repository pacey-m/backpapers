"""Data layer with an injected (offline) price provider and a temporary cache dir."""
import pandas as pd
import pytest

from engine import calendar as cal
from engine import config, data

T = pd.Timestamp


@pytest.fixture
def tmp_cache(tmp_path, monkeypatch):
    """Temporary cache, with the optional T-bill cash rate switched on (the tests below check it)."""
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(config, "RISK_FREE_TICKER", "^IRX")
    data._FETCHED_THIS_PROCESS.clear()
    yield tmp_path
    data._FETCHED_THIS_PROCESS.clear()


def test_cash_earns_nothing_by_default(tmp_cache, monkeypatch):
    monkeypatch.setattr(config, "RISK_FREE_TICKER", None)
    last = {"A": T("2018-06-29")}            # no T-bill series is needed (or downloaded)
    mkt = data.load_market(["A"], now_utc=T("2018-06-29 23:00", tz="UTC"), provider=fake_provider(last),
                           with_factors=False)
    assert (mkt.rf == 0.0).all() and len(mkt.rf) == len(mkt.prices)
    assert not (tmp_cache / "_IRX.parquet").exists()


def fake_provider(last_dates):
    def provider(ticker, start):
        idx = cal.sessions(start, last_dates[ticker])
        value = 2.0 if ticker == config.RISK_FREE_TICKER else 100.0
        return pd.Series(value, index=idx, name=ticker) * (1 + 0.001 * pd.Series(range(len(idx)), index=idx))
    return provider


def test_load_market_with_lagging_ticker_and_cache(tmp_cache):
    last = {"A": T("2018-06-29"), "B": T("2018-06-28"), config.RISK_FREE_TICKER: T("2018-06-29")}
    now = T("2018-06-29 23:00", tz="UTC")
    mkt = data.load_market(["A", "B"], now_utc=now, provider=fake_provider(last), with_factors=False)
    # B has no 2018-06-29 close yet, so the whole market stops at 2018-06-28 (no fake 0% day).
    assert mkt.end == T("2018-06-28") and mkt.prices.index[-1] == T("2018-06-28")
    assert not mkt.prices.isna().any().any()
    assert mkt.rf.iloc[0] == pytest.approx(2.0 / 100 / 252)
    assert (tmp_cache / "A.parquet").exists() and (tmp_cache / "_IRX.parquet").exists()

    # Network down on the next run: stale cache is used instead of failing.
    data._FETCHED_THIS_PROCESS.clear()

    def broken(ticker, start):
        raise ConnectionError("offline")

    again = data.load_market(["A", "B"], now_utc=now, provider=broken, with_factors=False)
    assert again.end == T("2018-06-28")


def test_cash_accrues_at_previous_sessions_yield(tmp_cache):
    # Yield rises every session; day d must earn the yield known at the close of d-1.
    last = {"A": T("2018-06-29"), config.RISK_FREE_TICKER: T("2018-06-29")}
    mkt = data.load_market(["A"], now_utc=T("2018-06-29 23:00", tz="UTC"), provider=fake_provider(last),
                           with_factors=False)
    irx = fake_provider(last)(config.RISK_FREE_TICKER, T(config.DATA_START)).reindex(mkt.rf.index)
    assert mkt.rf.iloc[1:].to_numpy() == pytest.approx((irx.shift(1) / 100 / 252).iloc[1:].to_numpy())
    assert mkt.rf.iloc[0] == pytest.approx(irx.iloc[0] / 100 / 252)


def test_failed_ticker_is_left_out_but_risk_free_failure_raises(tmp_cache):
    last = {"A": T("2018-06-29"), config.RISK_FREE_TICKER: T("2018-06-29")}
    good = fake_provider(last)

    def provider(ticker, start):
        if ticker == "ZZZQX":
            raise RuntimeError("empty response")
        return good(ticker, start)

    now = T("2018-06-29 23:00", tz="UTC")
    mkt = data.load_market(["A", "ZZZQX"], now_utc=now, provider=provider, with_factors=False)
    assert list(mkt.prices.columns) == ["A"] and mkt.end == T("2018-06-29")
    data._FETCHED_THIS_PROCESS.clear()
    with pytest.raises(RuntimeError, match="any ticker"):
        data.load_market(["ZZZQX"], now_utc=now, provider=provider, with_factors=False)


def test_cache_never_stores_rows_after_last_completed_session(tmp_cache):
    # At 15:00 UTC on 2018-06-29 the session is not complete; a provider that already
    # returns that day's (partial) bar must not leak into the cache.
    last = {"A": T("2018-06-29"), config.RISK_FREE_TICKER: T("2018-06-29")}
    mkt = data.load_market(["A"], now_utc=T("2018-06-29 15:00", tz="UTC"), provider=fake_provider(last),
                           with_factors=False)
    assert mkt.end == T("2018-06-28")
    cached = pd.read_parquet(tmp_cache / "A.parquet")
    assert cached.index.max() == T("2018-06-28")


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
