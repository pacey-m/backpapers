"""Company accounts as they were known on each day, from the SEC's free filing data.

A strategy on an index universe "with accounts" (config.UNIVERSES "accounts", e.g. "SP500_ACCOUNTS")
gets ``ctx.accounts`` (engine/interface.py: Accounts): the figures of today's members from the annual
and quarterly reports filed **before** the decision date, their market value and their industry.

Source: ``data.sec.gov`` (no key), one file per company with every figure it ever tagged (from about
2009-2010), each with its filing date. Nothing here knows a figure before its filing date, and a
figure corrected in a later filing counts as corrected only from that filing on.

Files in the data vault (written by :func:`collect`, part of engine/collect.py)
------------------------------------------------------------------------------
::

    accounts/tickers.csv         ticker,cik,sic,before,until   which company a ticker was while in the index

    accounts/facts/<CIK>.csv     kind,end,filed,<items>
    accounts/closes/<TICKER>.csv date,close,split     closes as traded: month-ends and split days

``before``: the number that company, or the ticker's earlier owner, filed under until the day ``until``
(blank: until the later number's first annual or quarterly report).

``kind``: A = a fiscal year, Q = a fiscal quarter, S = the share count on a report's cover (and the
public float). A row holds all that was known about the period ending ``end`` after the filing of
``filed``; a later filing that changes or adds a figure adds a row.

Quarters: income statements tag three-month figures, cash flow statements only the year to date, and
no report tags the fourth quarter. So a missing quarter is the longer span minus the span that ended
a quarter earlier, both as known that day.

Market value = shares outstanding x the price as traded, with splits between the two dates put in.
Companies with several share classes have one value, that of the whole company, under each ticker.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import logging
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from engine import config, store, web
from engine.interface import ACCOUNT_ITEMS, Accounts

log = logging.getLogger(__name__)

URL = "https://data.sec.gov"
AGENT = "backpapers-research/1.0"      # never a name or address (CLAUDE.md)
PER_SECOND = 8.0                       # the SEC allows 10 requests a second
#: A company whose latest report covers a period that ended longer ago than this has no figures.
STALE_DAYS = {"A": 550, "Q": 280}
#: Market value is left out when it is this far from the public float the company itself states, carried on with its price.
FLOAT_RANGE = (0.3, 30.0)
#: Fewer shares than this are a shell company before its spin-off, not the listed one.
MIN_SHARES = 1e6
#: Share count: how old the cover page may be before the balance sheet or income statement is used.
SHARES_STALE_DAYS = 400
#: ... and how far it may be behind them (companies with two share classes often stop giving one number).
COVER_BEHIND_DAYS = 100

_REV = ("RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet",
        "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueGoodsNet")
_CF = ("NetCashProvidedByUsedIn{}Activities", "NetCashProvidedByUsedIn{}ActivitiesContinuingOperations")
#: item -> the SEC's tags for it, first choice first.
STOCKS: dict[str, tuple[str, ...]] = {       # measured at the end of a period
    "assets": ("Assets",),
    "current_assets": ("AssetsCurrent",),
    "cash": ("CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
             "CashAndDueFromBanks", "Cash"),
    "short_investments": ("ShortTermInvestments", "MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent",
                          "AvailableForSaleSecuritiesCurrent"),
    "receivables": ("AccountsReceivableNetCurrent", "ReceivablesNetCurrent", "AccountsNotesAndLoansReceivableNetCurrent"),
    "inventory": ("InventoryNet", "InventoryNetOfAllowancesCustomerAdvancesAndProgressBillings"),
    "ppe_net": ("PropertyPlantAndEquipmentNet",
                "PropertyPlantAndEquipmentAndFinanceLeaseRightOfUseAssetAfterAccumulatedDepreciationAndAmortization"),
    "ppe_gross": ("PropertyPlantAndEquipmentGross",),
    "goodwill": ("Goodwill",),
    "intangibles": ("IntangibleAssetsNetExcludingGoodwill", "FiniteLivedIntangibleAssetsNet"),
    "liabilities": ("Liabilities",),
    "current_liabilities": ("LiabilitiesCurrent",),
    "payables": ("AccountsPayableCurrent", "AccountsPayableTradeCurrent", "AccountsPayableAndAccruedLiabilitiesCurrent"),
    "tax_payable": ("AccruedIncomeTaxesCurrent", "TaxesPayableCurrent"),
    "debt_current": ("DebtCurrent", "LongTermDebtAndCapitalLeaseObligationsCurrent", "LongTermDebtCurrent", "ShortTermBorrowings"),
    "debt_long": ("LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations", "LongTermDebt"),
    "deferred_tax": ("DeferredIncomeTaxLiabilitiesNet", "DeferredTaxLiabilitiesNoncurrent", "DeferredTaxLiabilities"),
    "equity": ("StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"),
    "minority_interest": ("MinorityInterest",),
    "preferred": ("PreferredStockValue", "PreferredStockValueOutstanding"),
    "retained_earnings": ("RetainedEarningsAccumulatedDeficit",),
}
FLOWS: dict[str, tuple[str, ...]] = {        # earned or spent during a period
    "revenue": ("Revenues", *_REV),
    "cogs": ("CostOfGoodsAndServicesSold", "CostOfRevenue", "CostOfGoodsSold"),
    "gross_profit": ("GrossProfit",),
    "sga": ("SellingGeneralAndAdministrativeExpense", "GeneralAndAdministrativeExpense"),
    "rnd": ("ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"),
    "advertising": ("AdvertisingExpense", "MarketingAndAdvertisingExpense"),
    "depreciation": ("DepreciationDepletionAndAmortization", "DepreciationAmortizationAndAccretionNet",
                     "DepreciationAndAmortization", "Depreciation"),
    "operating_income": ("OperatingIncomeLoss",),
    "interest_expense": ("InterestExpense", "InterestExpenseNonoperating", "InterestExpenseDebt", "InterestPaidNet", "InterestPaid"),
    "pretax_income": ("IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
                      "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments"),
    "income_tax": ("IncomeTaxExpenseBenefit",),
    "income_before_extraordinary": ("IncomeLossFromContinuingOperations", "NetIncomeLoss", "ProfitLoss"),
    "net_income": ("NetIncomeLoss", "ProfitLoss", "NetIncomeLossAvailableToCommonStockholdersBasic"),
    "operating_cash_flow": tuple(t.format("Operating") for t in _CF),
    "investing_cash_flow": tuple(t.format("Investing") for t in _CF),
    "financing_cash_flow": tuple(t.format("Financing") for t in _CF),
    "capex": ("PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"),
    "acquisitions": ("PaymentsToAcquireBusinessesNetOfCashAcquired",),
    "dividends": ("PaymentsOfDividends", "PaymentsOfDividendsCommonStock"),
    "buybacks": ("PaymentsForRepurchaseOfCommonStock", "PaymentsForRepurchaseOfEquity"),
    "stock_issued": ("ProceedsFromIssuanceOfCommonStock", "ProceedsFromIssuanceOrSaleOfEquity",
                     "ProceedsFromStockOptionsExercised"),
    "debt_issued": ("ProceedsFromIssuanceOfLongTermDebt", "ProceedsFromIssuanceOfDebt"),
    "debt_repaid": ("RepaymentsOfLongTermDebt", "RepaymentsOfDebt"),
    "stock_compensation": ("ShareBasedCompensation",),
}
#: Share counts: never differenced between spans.
SHARES: dict[str, tuple[str, ...]] = {
    "shares": ("CommonStockSharesOutstanding",),
    "shares_basic": ("WeightedAverageNumberOfSharesOutstandingBasic", "WeightedAverageNumberOfShareOutstandingBasicAndDiluted"),
    "shares_diluted": ("WeightedAverageNumberOfDilutedSharesOutstanding",),
}
ITEMS = [*STOCKS, *FLOWS, *SHARES]
COLUMNS = ["kind", "end", "filed", *ITEMS, "public_float"]
assert ACCOUNT_ITEMS == tuple(ITEMS), "engine/interface.py lists the items strategies may ask for"


# --------------------------------------------------------------------------- #
# the SEC's file -> rows
# --------------------------------------------------------------------------- #
def _days(start: str, end: str) -> int:
    return (pd.Timestamp(end) - pd.Timestamp(start)).days


_days = lru_cache(maxsize=200_000)(_days)


def _kind(days: int) -> str | None:
    """A year, a quarter, or another span."""
    return "A" if 340 <= days <= 390 else "Q" if 75 <= days <= 105 else None


def parse(facts: dict) -> pd.DataFrame:
    """One company's file (``companyfacts``) -> rows as described in the module docstring."""
    gaap, dei = facts.get("us-gaap", {}), facts.get("dei", {})
    tags = {tag: item for group in (STOCKS, FLOWS, SHARES) for item, names in group.items() for tag in names}
    filings: dict[str, list[tuple]] = {}
    for tag in dict.fromkeys(tags):
        for unit, entries in gaap.get(tag, {}).get("units", {}).items():
            if unit not in ("USD", "shares"):
                continue
            for e in entries:
                filings.setdefault(e["filed"], []).append((tag, e.get("start"), e["end"], float(e["val"])))
    instant: dict[str, dict[str, float]] = {}                 # tag -> end -> value
    span: dict[str, dict[str, dict[str, float]]] = {}         # tag -> end -> start -> value
    emitted: dict[tuple[str, str], tuple] = {}
    periods: dict[str, set[str]] = {}                         # end -> kinds of period that end there
    rows = []

    def quarter(tag: str, end: str) -> float | None:
        """The three months to ``end``: as tagged, else a longer span minus the one a quarter shorter."""
        mine = span.get(tag, {}).get(end, {})
        for start, v in mine.items():
            if _kind(_days(start, end)) == "Q":
                return v
        if tag in shares:
            return None
        for start, v in mine.items():
            for other, by in span[tag].items():
                if start in by and other < end and _kind(_days(other, end)) == "Q":
                    return v - by[start]
        return None

    def year(tag: str, end: str) -> float | None:
        return next((v for start, v in span.get(tag, {}).get(end, {}).items() if _kind(_days(start, end)) == "A"), None)

    shares = {t for names in SHARES.values() for t in names}
    for filed in sorted(filings):
        touched = set()
        for tag, start, end, value in filings[filed]:
            if start is None:
                instant.setdefault(tag, {})[end] = value
            else:
                span.setdefault(tag, {}).setdefault(end, {})[start] = value
                days = _days(start, end)
                if _kind(days):
                    periods.setdefault(end, set()).add(_kind(days))
                if 160 <= days <= 390:                        # a year to date: its last quarter can be told
                    periods.setdefault(end, set()).add("Q")
            touched.add(end)
        for end in sorted(touched):
            for kind in sorted(periods.get(end, ())):
                flow = year if kind == "A" else quarter
                got = [next((v for t in names if (v := instant.get(t, {}).get(end)) is not None), None) for names in STOCKS.values()]
                got += [next((v for t in names if (v := flow(t, end)) is not None), None) for names in FLOWS.values()]
                got += [next((v for t in names if (v := instant.get(t, {}).get(end, flow(t, end))) is not None), None)
                        for names in SHARES.values()]
                row = dict(zip(ITEMS, got))
                _derive(row)
                new = tuple(row.values())
                if any(v is not None for v in new) and emitted.get((kind, end)) != new:
                    emitted[kind, end] = new
                    rows.append((kind, end, filed, *new, None))
    rows += _covers(dei)
    out = pd.DataFrame(rows, columns=COLUMNS)
    out["end"], out["filed"] = pd.to_datetime(out["end"]), pd.to_datetime(out["filed"])
    out[COLUMNS[3:]] = out[COLUMNS[3:]].astype(float)
    return out.sort_values(["filed", "kind", "end"], kind="stable").reset_index(drop=True)


def _derive(row: dict) -> None:
    """Fill totals many companies leave out from the ones they give."""
    if row["gross_profit"] is None and row["revenue"] is not None and row["cogs"] is not None:
        row["gross_profit"] = row["revenue"] - row["cogs"]
    if row["cogs"] is None and row["revenue"] is not None and row["gross_profit"] is not None:
        row["cogs"] = row["revenue"] - row["gross_profit"]
    if row["liabilities"] is None and row["assets"] is not None and row["equity"] is not None:
        row["liabilities"] = row["assets"] - row["equity"] - (row["minority_interest"] or 0.0)


def _covers(dei: dict) -> list[tuple]:
    """The cover page's share count and public float, as rows of kind S."""
    got: dict[tuple[str, str], dict[str, float]] = {}
    for tag, unit, name in (("EntityCommonStockSharesOutstanding", "shares", "shares"), ("EntityPublicFloat", "USD", "public_float")):
        for e in dei.get(tag, {}).get("units", {}).get(unit, []):
            if e["val"] > 0:
                got.setdefault((e["end"], e["filed"]), {})[name] = float(e["val"])
    k = ITEMS.index("shares")
    return [("S", end, filed, *[v.get("shares") if i == k else None for i in range(len(ITEMS))], v.get("public_float"))
            for (end, filed), v in got.items()]


# --------------------------------------------------------------------------- #
# reading: what was known on a day
# --------------------------------------------------------------------------- #
class AccountsData:
    """The accounts of an index's stocks. Only :meth:`at` hands figures to a strategy."""

    def __init__(self, facts: dict[str, pd.DataFrame], sic: dict[str, int], closes: dict[str, pd.DataFrame],
                 index: pd.DataFrame, cik: dict[str, int] | None = None) -> None:
        """``facts`` and ``closes`` by ticker (two classes of one company share a frame); ``index``:
        the stocks' total-return index (UniverseData.base), which carries a month-end price on to the day."""
        self.sic, self.cik = sic, cik or {}
        self._days = index.index.to_numpy("datetime64[D]")
        self._level = {t: index[t].ffill().to_numpy(float) for t in closes if t in index.columns}
        self._rows = {t: (f["filed"].to_numpy("datetime64[D]"), f["end"].to_numpy("datetime64[D]"), f["kind"].to_numpy(str),
                          f[ITEMS + ["public_float"]].to_numpy(float)) for t, f in facts.items()}
        self._closes = {t: self._with_real_splits(t, c) for t, c in closes.items()}
        self._known = lru_cache(maxsize=3000)(self._known)

    def _at(self, ticker: str, day: np.datetime64) -> float:
        """The ticker's total-return index on ``day`` (or the last one before it)."""
        i = int(np.searchsorted(self._days, day, side="right")) - 1
        return float(self._level[ticker][i]) if i >= 0 else float("nan")

    def _with_real_splits(self, ticker: str, c: pd.DataFrame) -> tuple:
        """(days, closes, splits) without the "splits" the price does not show: Alpaca books a spin-off
        of one new share per three as a split too, though nobody's number of shares changed."""
        days, close, split = c.index.to_numpy("datetime64[D]"), c["close"].to_numpy(float), c["split"].to_numpy(float).copy()
        for i in np.nonzero(split != 1.0)[0]:
            if i and ticker in self._level:
                then, now = self._at(ticker, days[i - 1]), self._at(ticker, days[i])
                shown = np.log(close[i - 1] * now / then / close[i])
                if abs(shown - np.log(split[i])) > abs(shown):
                    split[i] = 1.0
        return days, close, split

    @property
    def tickers(self) -> list[str]:
        return sorted(self._rows)

    def __getstate__(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if k != "_known"}

    def __setstate__(self, state: dict) -> None:
        self.__dict__.update(state)
        self._known = lru_cache(maxsize=3000)(type(self)._known.__get__(self))

    def _known(self, ticker: str, n: int) -> tuple:
        """After the first ``n`` rows of a ticker: {"A" / "Q": (newest period end, values by periods back and
        item, [period ends, filing dates] by periods back)} and "shares": [(as of, filed, count)], "float"."""
        filed, end, kind, values = (x[:n] for x in self._rows[ticker])
        out, rows, s = {}, {}, ITEMS.index("shares")
        for k in "AQS":
            pos = np.nonzero(kind == k)[0]
            last = dict(zip(end[pos].tolist(), pos.tolist()))         # the latest row of each period
            rows[k] = [last[e] for e in sorted(last, reverse=True)][:60]
        for k, step, depth in (("A", 365.25, config.ACCOUNT_YEARS), ("Q", 91.3125, config.ACCOUNT_QUARTERS)):
            if not rows[k]:
                continue
            newest = end[rows[k][0]]
            grid, dates = np.full((depth, len(ITEMS)), np.nan), np.full((2, depth), np.datetime64("NaT", "D"))
            for i in reversed(rows[k]):                               # two ends in one slot: the newer wins
                back = int(np.rint((newest - end[i]).astype(int) / step))
                if back < depth:
                    grid[back], dates[0, back], dates[1, back] = values[i, :len(ITEMS)], end[i], filed[i]
            out[k] = (newest, grid, dates)
        cover = [(end[i], filed[i], values[i, s]) for i in rows["S"] if values[i, s] >= MIN_SHARES]
        sheet = [(end[i], filed[i], x) for i in rows["Q"] for x in values[i, s:s + 3][values[i, s:s + 3] >= MIN_SHARES][:1]]
        usual = np.median([x for *_, x in cover + sheet]) if cover or sheet else 1.0      # some file in thousands
        cover, sheet = ([c for c in cs if 1 / 300 < c[2] / usual < 300][:2] for cs in (cover, sheet))
        late = bool(cover and sheet) and (sheet[0][0] - cover[0][0]).astype(int) > COVER_BEHIND_DAYS
        out["shares"] = (sheet, cover) if late else (cover, sheet)
        out["float"] = next(((end[i], values[i, -1]) for i in rows["S"] if values[i, -1] > 0), None)
        return out

    def at(self, date: pd.Timestamp, tickers: list[str]) -> Accounts:
        """What was known before ``date`` about ``tickers`` (one without accounts has NaN)."""
        day = np.datetime64(pd.Timestamp(date), "D")
        depth = {"A": config.ACCOUNT_YEARS, "Q": config.ACCOUNT_QUARTERS}
        values = {k: np.full((n, len(ITEMS), len(tickers)), np.nan) for k, n in depth.items()}
        dates = {k: np.full((2, n, len(tickers)), np.datetime64("NaT", "D")) for k, n in depth.items()}
        cap = np.full(len(tickers), np.nan)
        for j, t in enumerate(tickers):
            if t not in self._rows:
                continue
            n = int(np.searchsorted(self._rows[t][0], day, side="left"))      # filed before the day, never on it
            if not n:
                continue
            known = self._known(t, n)
            for k in depth:
                if k in known and (day - known[k][0]).astype(int) <= STALE_DAYS[k]:
                    values[k][:, :, j], dates[k][:, :, j] = known[k][1:]
            cap[j] = self._market_cap(t, known, day)
        return Accounts(tickers=tuple(tickers), annual_values=values["A"], quarterly_values=values["Q"],
                        annual_dates=dates["A"], quarterly_dates=dates["Q"],
                        market_cap=pd.Series(cap, index=list(tickers), dtype=float),
                        industry=pd.Series([self.sic.get(t, np.nan) for t in tickers], index=list(tickers), dtype=float))

    def _market_cap(self, ticker: str, known: dict, day: np.datetime64) -> float:
        """Share count (the cover page's, else the balance sheet's) times the price of ``day``."""
        found = next((f for f in known["shares"] if f and (day - f[0][0]).astype(int) <= SHARES_STALE_DAYS), None)
        if not found or ticker not in self._closes:
            return float("nan")
        days, close, split = self._closes[ticker]
        m = int(np.searchsorted(days, day, side="right")) - 1
        if m < 0 or ticker not in self._level:
            return float("nan")
        then, now = self._at(ticker, days[m]), self._at(ticker, day)
        shares = self._shares_now(found, days, split, day)
        value = shares * close[m] * (now / then if then and then == then else 1.0)
        if known["float"]:
            since, public = known["float"]
            was = self._at(ticker, since)                       # the float at today's price
            if not FLOAT_RANGE[0] <= value / (public * (now / was if was > 0 else 1.0)) <= FLOAT_RANGE[1]:
                return float("nan")
        return float(value)

    @staticmethod
    def _shares_now(found: list[tuple], days: np.ndarray, split: np.ndarray, day: np.datetime64) -> float:
        """The latest count with every later split in it. A split between the count's own date and its filing
        may already be in the count or not: whichever is closer to the count before it."""
        def after(since) -> float:
            return float(np.prod(split[(days > since) & (days <= day)]))
        end, filed, count = found[0]
        plain, stated = count * after(end), count * after(filed)
        if plain == stated:
            return plain
        if len(found) < 2:
            return stated
        before = found[1][2] * after(found[1][1])
        return min((stated, plain), key=lambda x: abs(np.log(x / before)))

    def fingerprint(self, upto=None) -> str:
        """Hash of everything filed (and traded) before ``upto``, or of everything."""
        h = hashlib.sha256()
        cut = np.datetime64(pd.Timestamp(upto), "D") if upto is not None else np.datetime64("9999-01-01", "D")
        for t in sorted(self._rows):
            n = int(np.searchsorted(self._rows[t][0], cut, side="left"))
            h.update(f"{t}|{self.sic.get(t)}".encode())
            for x in self._rows[t]:
                h.update(np.asarray(x[:n]).tobytes())
            if t in self._closes:
                n = int(np.searchsorted(self._closes[t][0], cut, side="left"))
                for x in self._closes[t]:
                    h.update(x[:n].tobytes())
        return h.hexdigest()


def folder(root: Path) -> Path:
    return root / "accounts"


def read_map(root: Path) -> pd.DataFrame:
    """tickers.csv: index = ticker, columns cik, sic, before, until."""
    path = folder(root) / "tickers.csv"
    if not path.exists():
        return pd.DataFrame({"cik": [], "sic": [], "before": [], "until": []}, index=pd.Index([], name="ticker"))
    return pd.read_csv(path, index_col="ticker", keep_default_na=False, na_values=[""])


def _numbers(known: pd.DataFrame, ticker: str) -> tuple[int, ...]:
    """The company numbers of a ticker, the earlier one first."""
    return tuple(int(known.at[ticker, c]) for c in ("before", "cik") if pd.notna(known.at[ticker, c]))


def _joined(before: pd.DataFrame, after: pd.DataFrame, until) -> pd.DataFrame:
    """The earlier company number's rows up to ``until``, then the later one's."""
    reports = after.loc[after["kind"] != "S", "filed"]
    day = pd.Timestamp(until) if pd.notna(until) else reports.min() if len(reports) else pd.Timestamp.max
    return pd.concat([before[before["filed"] < day], after[after["filed"] >= day]], ignore_index=True)


def load(root: Path, index: pd.DataFrame) -> AccountsData:
    """The stored accounts of the stocks in ``index`` (UniverseData.base)."""
    known = read_map(root)
    facts, closes, by_cik = {}, {}, {}
    for t in index.columns:
        if t not in known.index:
            continue
        ciks = _numbers(known, t)
        if ciks not in by_cik:
            paths = [folder(root) / "facts" / f"{c}.csv" for c in ciks]
            parts = [pd.read_csv(p, parse_dates=["end", "filed"]) if p.exists()
                     else pd.DataFrame(columns=COLUMNS) for p in paths]
            by_cik[ciks] = _joined(*parts, known.at[t, "until"]) if len(parts) == 2 else parts[0]
        if not len(by_cik[ciks]):
            continue
        facts[t] = by_cik[ciks]
        path = folder(root) / "closes" / f"{store.safe(t)}.csv"
        if path.exists():
            closes[t] = pd.read_csv(path, index_col=0, parse_dates=True)
    if not facts:
        raise FileNotFoundError(f"no company accounts in {folder(root)}")
    sic = {t: int(known.at[t, "sic"]) for t in facts if pd.notna(known.at[t, "sic"])}
    return AccountsData(facts, sic, closes, index, {t: int(known.at[t, "cik"]) for t in facts})


# --------------------------------------------------------------------------- #
# collecting
# --------------------------------------------------------------------------- #
def sec(path: str, limit: web.RateLimit) -> dict:
    """One of the SEC's JSON files."""
    body = web.get(f"{URL}/{path}", headers={"User-Agent": AGENT, "Accept-Encoding": "gzip"}, limit=limit)
    return json.loads(gzip.decompress(body) if body[:2] == b"\x1f\x8b" else body)


def trading_rows(raw: pd.Series, split: pd.Series) -> pd.DataFrame:
    """Closes as traded (``raw``) and adjusted for splits only -> the rows of closes/<TICKER>.csv:
    the last session of each month and every split day, with the day's split ratio (2 = two for one)."""
    both = raw.index.intersection(split.index)
    factor = (raw[both] / split[both]).where(lambda x: x > 0).ffill()
    ratio = (factor.shift() / factor).fillna(1.0)
    ratio = ratio.where((ratio - 1).abs() > 0.03, 1.0).round(6)      # cents make the quotient wobble
    month_end = pd.Series(both, index=both).groupby(both.to_period("M")).transform("max") == both
    keep = month_end.to_numpy() | (ratio != 1.0).to_numpy()
    return pd.DataFrame({"close": raw[both], "split": ratio})[keep].rename_axis("date")


def collect(root: Path, name: str, end: pd.Timestamp, fetch=None, ask=None) -> list[str]:
    """Bring the accounts of index ``name`` up to date: today's members every night, a company that
    left the index once after it left. Returns problems."""
    from engine import alpaca
    from engine import calendar as cal
    from engine import universe as uni

    limit = web.RateLimit(PER_SECOND)
    ask = ask or (lambda path: sec(path, limit))
    members, _ = uni.load_membership(name, cal.sessions(config.UNIVERSE_DATA_START, end), root)
    last, today = uni.last_membership(members), set(uni.members_today(members))
    known, problems = read_map(root), []
    ciks = uni.current_ciks(uni.source_path(root, uni.source_name(name), "current").read_text(encoding="utf-8"))
    new = {t: ciks[t] for t in sorted(today & set(ciks)) if t not in known.index or int(known.at[t, "cik"]) != ciks[t]}
    for t, cik in new.items():
        try:
            if t in known.index:           # a reorganisation: the old number's reports stay its history
                known.loc[t, ["before", "until"]] = [known.at[t, "cik"], None]
            known.loc[t, ["cik", "sic"]] = [cik, int(ask(f"submissions/CIK{cik:010d}.json").get("sic") or 0) or np.nan]
        except Exception as exc:
            problems.append(f"{t}: {exc}")
    if new:
        known.index.name = "ticker"
        store.write_text(folder(root) / "tickers.csv", known.sort_index().astype({"cik": "int64"}).astype({"sic": "Int64", "before": "Int64"}).to_csv())
    live = {int(known.at[t, "cik"]) for t in today if t in known.index}
    want = {c for t in last if t in known.index for c in _numbers(known, t)}

    def one(cik: int) -> str | None:
        path = folder(root) / "facts" / f"{cik}.csv"
        if path.exists() and cik not in live:
            return None
        try:
            text = parse(ask(f"api/xbrl/companyfacts/CIK{cik:010d}.json").get("facts", {})).to_csv(index=False, float_format="%.15g")
        except Exception as exc:
            return f"accounts of company {cik}: {exc}"
        old = path.read_text(encoding="utf-8") if path.exists() else ""
        if len(text) < 0.8 * len(old):
            return f"accounts of company {cik}: the new file is much shorter, kept the old one"
        if text != old:
            store.write_text(path, text)
        return None

    with ThreadPoolExecutor(6) as pool:
        problems += [p for p in pool.map(one, sorted(want)) if p]
    missing = sorted(t for t in today if t not in known.index)
    if missing:
        problems.append(f"no company number for {', '.join(missing)}")
    try:
        problems += _closes(root, last, today, end, fetch or alpaca.http_fetch())
    except alpaca.AlpacaError as exc:
        problems += [f"{t}: closes as traded: {exc}" for t in sorted(today)]
    return problems


def _closes(root: Path, last: dict[str, pd.Timestamp], today: set[str], end: pd.Timestamp, fetch) -> list[str]:
    """closes/<TICKER>.csv for every stock, from Alpaca."""
    from engine import alpaca

    jobs: dict[tuple, list[str]] = {}
    for t, left in last.items():
        path = folder(root) / "closes" / f"{store.safe(t)}.csv"
        have = path.exists()
        if have and t not in today:
            continue
        start = end - pd.Timedelta(days=100) if have else pd.Timestamp(config.UNIVERSE_DATA_START)
        jobs.setdefault((start, None if t in today else left), []).append(t)
    problems = []
    for (start, asof), tickers in jobs.items():
        for k in range(0, len(tickers), 50):
            names = {alpaca.symbol(t): t for t in tickers[k:k + 50]}
            try:
                raw, split = (alpaca.fetch_closes(fetch, list(names), start, end, a, asof) for a in ("raw", "split"))
            except alpaca.AlpacaError as exc:
                problems += [f"{t}: {exc}" for t in names.values()]
                continue
            for s, t in names.items():
                if not len(raw[s]):
                    problems.append(f"{t}: no closes as traded")
                    continue
                fresh = trading_rows(raw[s], split[s])
                if t in today:          # the running month has no month-end yet
                    fresh = fresh[(fresh.index < end.replace(day=1)) | (fresh["split"] != 1.0)]
                path = folder(root) / "closes" / f"{store.safe(t)}.csv"
                if path.exists():
                    old = pd.read_csv(path, index_col=0, parse_dates=True)
                    fresh = pd.concat([old, fresh[fresh.index > old.index[-1]]]) if len(old) else fresh
                text = fresh.to_csv(float_format="%.10g")
                if not path.exists() or path.read_text(encoding="utf-8") != text:
                    store.write_text(path, text)
    return problems
