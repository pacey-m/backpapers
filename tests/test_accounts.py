"""Company accounts: nothing is known before its filing date, quarters come out of year-to-date figures."""
from __future__ import annotations

import pickle

import numpy as np
import pandas as pd
import pytest

from engine import accounts as acc
from engine import backtest as bt
from engine import config
from engine import universe as uni
from engine.data import make_market
from engine.interface import ACCOUNT_ITEMS, BaseStrategy
from engine.library import MarketHasher
from tests.helpers import synth_market, synth_prices


def fact(end, val, filed, start=None, form="10-Q"):
    return {"end": end, "val": val, "filed": filed, "form": form} | ({"start": start} if start else {})


def company(scale=1.0) -> dict:
    """A calendar-year company: 2016 and the first three quarters of 2017."""
    def usd(*rows):
        return {"units": {"USD": [dict(r, val=r["val"] * scale) for r in rows]}}
    return {
        "us-gaap": {
            "Assets": usd(fact("2016-12-31", 100, "2017-02-20"), fact("2017-03-31", 104, "2017-05-01"),
                          fact("2017-06-30", 108, "2017-08-01"), fact("2016-12-31", 99, "2017-08-01")),
            "StockholdersEquity": usd(fact("2016-12-31", 40, "2017-02-20")),
            "NetIncomeLoss": usd(fact("2016-12-31", 10, "2017-02-20", "2016-01-01"),
                                 fact("2016-09-30", 6, "2016-11-01", "2016-01-01"),
                                 fact("2017-03-31", 3, "2017-05-01", "2017-01-01")),
            "NetCashProvidedByUsedInOperatingActivities": usd(fact("2017-03-31", 5, "2017-05-01", "2017-01-01"),
                                                              fact("2017-06-30", 12, "2017-08-01", "2017-01-01")),
            "Revenues": usd(fact("2016-12-31", 50, "2017-02-20", "2016-01-01")),
            "CostOfRevenue": usd(fact("2016-12-31", 30, "2017-02-20", "2016-01-01")),
        },
        "dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": [fact("2017-02-10", 1e6, "2017-02-20")]}},
                "EntityPublicFloat": {"units": {"USD": [fact("2016-06-30", 90e6, "2017-02-20")]}}},
    }


@pytest.fixture
def data():
    idx = synth_prices(("X",), "2016-06-01", "2018-12-31").index
    index = pd.DataFrame({"X": 50.0, "Y": 20.0}, index=idx)
    closes = pd.DataFrame({"close": [100.0, 50.0], "split": [1.0, 2.0]},
                          index=pd.DatetimeIndex(["2017-02-28", "2017-06-15"]))
    return acc.AccountsData({"X": acc.parse(company()), "Y": acc.parse(company(2.0))}, {"X": 3571}, {"X": closes}, index)


def test_a_figure_is_known_the_day_after_its_filing_and_not_before(data):
    at = lambda d: data.at(pd.Timestamp(d), ["X", "Y", "Z"]).annual("assets")
    assert at("2017-02-20").isna().all(axis=None)
    assert at("2017-02-21").loc[0, "X"] == 100 and at("2017-02-21").loc[0, "Y"] == 200
    assert at("2017-08-01").loc[0, "X"] == 100 and at("2017-08-02").loc[0, "X"] == 99      # corrected later
    assert at("2017-08-02")["Z"].isna().all()
    assert at("2018-12-20").isna().all(axis=None)                                          # out of date


def test_missing_quarters_are_the_longer_span_minus_the_shorter(data):
    a = data.at(pd.Timestamp("2017-08-02"), ["X"])
    assert a.quarterly("operating_cash_flow")["X"].tolist()[:2] == [7.0, 5.0]
    a = data.at(pd.Timestamp("2017-05-02"), ["X"])
    assert a.quarterly("net_income")["X"].tolist()[:2] == [3.0, 4.0]                       # fourth quarter: 10 - 6
    assert a.annual("gross_profit").loc[0, "X"] == 20 and a.annual("liabilities").loc[0, "X"] == 60
    assert a.annual("period_end").loc[0, "X"] == pd.Timestamp("2016-12-31")
    assert np.isnan(a.trailing("net_income")["X"])
    with pytest.raises(KeyError, match="no account item"):
        a.annual("ebitda")


def test_market_value_puts_later_splits_in(data):
    at = lambda d: data.at(pd.Timestamp(d), ["X", "Y"])
    assert at("2017-03-01").market_cap["X"] == 100e6
    assert at("2017-06-16").market_cap["X"] == 100e6             # twice the shares at half the price
    assert np.isnan(at("2017-03-01").market_cap["Y"])              # no traded closes
    assert at("2017-03-01").industry["X"] == 3571


@pytest.mark.parametrize("filed, count, close, split, expected", [
    ("2017-06-20", 2.02e6, 50.0, 2.0, 101e6),      # filed after the split and already in new shares
    ("2017-06-20", 1.01e6, 50.0, 2.0, 101e6),      # filed after the split but still in old shares
    ("2017-06-10", 1.01e6, 50.0, 2.0, 101e6),      # filed before the split
    ("2017-06-10", 1.01e6, 90.0, 1 / 3, 90.9e6)])  # a spin-off booked as a split: the price shows none
def test_a_split_around_the_filing_counts_once(filed, count, close, split, expected):
    c = company()
    c["dei"]["EntityCommonStockSharesOutstanding"]["units"]["shares"].append(fact("2017-06-05", count, filed))
    idx = synth_prices(("X",), "2016-06-01", "2018-12-31").index
    closes = pd.DataFrame({"close": [100.0, close], "split": [1.0, split]}, index=pd.DatetimeIndex(["2017-05-31", "2017-06-15"]))
    d = acc.AccountsData({"X": acc.parse(c)}, {}, {"X": closes}, pd.DataFrame({"X": 50.0}, index=idx))
    assert d.at(pd.Timestamp("2017-06-30"), ["X"]).market_cap["X"] == pytest.approx(expected)


def test_closes_as_traded_keep_month_ends_and_split_days():
    days = pd.bdate_range("2017-01-02", "2017-03-31")
    split = pd.Series(10.0, index=days)
    raw = split.where(days >= "2017-02-15", 20.0)
    rows = acc.trading_rows(raw, split)
    assert [f"{d:%m-%d}" for d in rows.index] == ["01-31", "02-15", "02-28", "03-31"]
    assert rows["split"].tolist() == [1.0, 2.0, 1.0, 1.0]


def test_strategies_get_the_accounts_of_the_days_members(data):
    px = synth_prices(("X", "Y", "SPY"), "2016-06-01", "2018-12-31")
    members = pd.DataFrame(True, index=px.index, columns=["X", "Y"])
    members.loc["2018-06-01":, "Y"] = False
    universe = uni.UniverseData("SP500_ACCOUNTS", px[["X", "Y"]], members, base=px[["X", "Y"]], accounts=data)
    market = make_market(px[["SPY"]], universes={"SP500_ACCOUNTS": universe})
    seen = {}

    class S(BaseStrategy):
        universe = ["SP500_ACCOUNTS", "SPY"]
        rebalance = "M"
        lookback = 20

        def weights(self, prices, ctx):
            seen[ctx.date] = list(ctx.accounts.annual("assets").columns)
            return {}
    bt.run_backtest(S(), market)
    assert seen[min(seen)] == ["X", "Y"] and seen[max(seen)] == ["X"]
    hashes = MarketHasher(market)
    m = market.for_universe(["SP500_ACCOUNTS", "SPY"])
    before = data.fingerprint("2017-08-01")
    assert before != data.fingerprint("2017-08-02") == data.fingerprint("2018-01-02")
    assert hashes._whole(m)
    assert pickle.loads(pickle.dumps(data)).at(pd.Timestamp("2017-05-02"), ["X"]).annual("assets").loc[0, "X"] == 100


def test_every_item_has_tags_and_the_index_keeps_its_source():
    assert set(acc.ITEMS) == set(ACCOUNT_ITEMS)
    assert uni.source_name("SP500_ACCOUNTS") == "SP500" and uni.source_name("SP500") == "SP500"
    assert config.UNIVERSES["SP500_ACCOUNTS"]["accounts"]


def test_collection_keeps_the_old_companys_reports_after_a_reorganisation(tmp_path, monkeypatch):
    """One night the index page shows a new company number: the old reports stay its history."""
    days = pd.bdate_range("2016-01-04", "2017-12-29")
    (acc.folder(tmp_path) / "facts").mkdir(parents=True)
    (acc.folder(tmp_path) / "tickers.csv").write_text("ticker,cik,sic,before,until\nX,1,3571,,\n")
    (tmp_path / "current.html").write_text("")
    monkeypatch.setattr(uni, "load_membership", lambda *a: (pd.DataFrame({"X": True}, index=days), None))
    monkeypatch.setattr(uni, "members_today", lambda m: ["X"])
    monkeypatch.setattr(uni, "source_path", lambda *a: tmp_path / "current.html")
    monkeypatch.setattr(uni, "current_ciks", lambda text: {"X": 2})
    monkeypatch.setattr(acc, "_closes", lambda *a: [])
    later = {"us-gaap": {"Assets": {"units": {"USD": [fact("2017-09-30", 7, "2017-11-01")]}},
                         "Revenues": {"units": {"USD": [fact("2017-09-30", 3, "2017-11-01", "2017-07-01")]}}}}
    answers = {"submissions/CIK0000000002.json": {"sic": "3572"},
               "api/xbrl/companyfacts/CIK0000000001.json": {"facts": company()},
               "api/xbrl/companyfacts/CIK0000000002.json": {"facts": later}}
    assert acc.collect(tmp_path, "SP500_ACCOUNTS", days[-1], fetch=object(), ask=answers.__getitem__) == []
    assert (acc.folder(tmp_path) / "tickers.csv").read_text().splitlines()[1] == "X,2,3572,1,"
    a = acc.load(tmp_path, pd.DataFrame({"X": 50.0}, index=days))
    assert a.at(pd.Timestamp("2017-10-31"), ["X"]).quarterly("assets").loc[0, "X"] == 108
    assert a.at(pd.Timestamp("2017-11-02"), ["X"]).quarterly("assets").loc[0, "X"] == 7


def test_the_made_up_accounts_of_the_strategy_tests_hold_every_item():
    market = synth_market(("SP500_ACCOUNTS",), "2015-01-02", "2018-12-31").for_universe(["SP500_ACCOUNTS"])
    for day in ("2017-12-28", "2018-11-30"):
        got = market.accounts.at(pd.Timestamp(day), [f"S{k:02d}" for k in range(20)])
        for item in ACCOUNT_ITEMS:
            assert got.annual(item).iloc[:3].notna().mean(axis=None) > 0.5 and got.trailing(item).notna().any(), item
        assert got.market_cap.notna().sum() >= 18 and got.industry.notna().sum() >= 19
