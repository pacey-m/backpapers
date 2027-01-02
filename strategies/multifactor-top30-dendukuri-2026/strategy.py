"""Five-signal multifactor stock ranking (top 30 of 50).

Paper: Dendukuri, R. (2026), "An Empirical Study of Volatility Regimes in a
Multifactor Equity Portfolio", Student Journal of Business and Economics 1(3),
82-91. doi:10.67521/sjbe.2026.018

Rules (meta.json "rules"):
1. The universe is the paper's fixed list of 50 stocks: AAPL, MSFT, AMZN, NVDA,
   GOOGL, META, BRK-B, LLY, JNJ, JPM, V, PG, XOM, UNH, MA, HD, CVX, ABBV, MRK,
   COST, PEP, KO, BAC, WMT, MCD, CSCO, CRM, ACN, TMO, LIN, ABT, ORCL, AMD, DIS,
   PFE, PM, INTC, INTU, TXN, AMGN, HON, UNP, LOW, SPGI, IBM, QCOM, GE, CAT, NKE
   and GS. On the last session of each month, a listed stock is eligible if the
   data show it as an S&P 500 member on that date and it has 253 daily adjusted
   closes up to and including that date with none missing (membership and
   lookback tests are our choice).
2. Price signals for each eligible stock: volatility is the sample standard
   deviation of the last 252 daily simple returns times the square root of 252.
   Momentum is today's adjusted close divided by the close 252 sessions earlier,
   minus 1. Momentum serves only to break ties.
3. Company signals use only filings available before the decision date. Trailing
   P/E is market value divided by net income summed over the last four fiscal
   quarters. Return on equity is that same net income divided by the latest
   reported equity. Revenue growth is the latest quarter's revenue divided by the
   revenue of the same quarter a year earlier, minus 1. Debt-to-equity is current
   debt plus long-term debt divided by the latest equity. If four quarters are
   not available, use the latest fiscal year's net income; if the year-apart
   quarters are not available, use the latest fiscal year's revenue over the
   previous year's. P/E is missing when earnings are zero or negative; return on
   equity and debt-to-equity are missing when equity is zero or negative. If only
   one of the two debt items is reported, the other counts as zero (these
   definitions are our choice).
4. Replace each missing company value with the median of the available values of
   that signal across the eligible stocks of the list on that date.
5. Across the eligible stocks, clip each of the five scoring signals and momentum
   at its own 1st and 99th percentiles. Then turn each into a z-score (value
   minus cross-sectional mean, divided by cross-sectional sample standard
   deviation). A z-score that cannot be computed is set to 0.
6. Flip the sign of the z-scores for P/E, volatility and debt-to-equity. The
   composite score is the simple average of five z-scores with equal weights:
   P/E, return on equity, revenue growth, volatility and debt-to-equity.
   Momentum gets no weight.
7. Rank the eligible stocks by composite score from high to low; stocks with
   equal scores are ordered by momentum z-score from high to low.
8. Hold the 30 top-ranked stocks long, each at a target weight of 1/30 of NAV.
   There are no short positions, no leverage and no market-timing or VIX filter.
9. Keep this portfolio until the next month-end ranking, when dropped names are
   sold, new names are bought and all 30 weights are reset to 1/30.

Implementation notes
* BRK-B and META are also looked up as BRK.B and FB.
* Four quarters count as available only if all four have net income and their
  period ends are consecutive (60 to 135 days apart).
* The year-earlier quarter is the one whose period ended closest to 365 days
  (within 30 days) before the latest quarter's.
* Latest equity and latest debt each come from the most recent period end that
  reports them, in the quarterly or the annual figures.
* If fewer than 30 listed stocks are eligible, nothing is held.
* Equal composite and momentum scores are ordered by ticker.
* The engine's forced first decision (not a month-end) ranks on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import Accounts, BaseStrategy, Context

STOCKS = [
    "AAPL", "MSFT", "AMZN", "NVDA", "GOOGL", "META", "BRK-B", "LLY", "JNJ", "JPM",
    "V", "PG", "XOM", "UNH", "MA", "HD", "CVX", "ABBV", "MRK", "COST",
    "PEP", "KO", "BAC", "WMT", "MCD", "CSCO", "CRM", "ACN", "TMO", "LIN",
    "ABT", "ORCL", "AMD", "DIS", "PFE", "PM", "INTC", "INTU", "TXN", "AMGN",
    "HON", "UNP", "LOW", "SPGI", "IBM", "QCOM", "GE", "CAT", "NKE", "GS",
]
ALIASES = {"BRK-B": ("BRK-B", "BRK.B"), "META": ("META", "FB")}
RETURN_DAYS = 252
TOP_N = 30
LOWER_PCT = 0.01
UPPER_PCT = 0.99
QUARTER_GAP_DAYS = (60, 135)
YEAR_DAYS = 365
YEAR_TOLERANCE_DAYS = 30
COMPANY_SIGNALS = ["pe", "roe", "growth", "de"]
SCORE_SIGNS = {"pe": -1.0, "roe": 1.0, "growth": 1.0, "vol": -1.0, "de": -1.0}


def _eligible(prices: pd.DataFrame) -> list[str]:
    """Columns of listed stocks that are members today and have a complete window."""
    if len(prices) < RETURN_DAYS + 1:
        return []
    window = prices.iloc[-(RETURN_DAYS + 1):]
    found: list[str] = []
    for stock in STOCKS:
        for name in ALIASES.get(stock, (stock,)):
            if name in window.columns and bool(window[name].notna().all()):
                found.append(name)
                break
    return found


def _latest(values: pd.Series, ends: pd.Series) -> float:
    """The reported value with the most recent period end (NaN if none)."""
    known = values.notna() & ends.notna()
    if not known.any():
        return np.nan
    newest = ends[known].sort_values(kind="stable").index[-1]
    return float(values[newest])


def _earnings(quarters: pd.Series, ends: pd.Series, years: pd.Series) -> float:
    """Net income of the last four consecutive quarters, else of the latest fiscal year."""
    last_four = quarters.iloc[:4]
    four_ends = ends.iloc[:4]
    if len(last_four) == 4 and last_four.notna().all() and four_ends.notna().all():
        stamps = four_ends.to_numpy()
        gaps = (stamps[:-1] - stamps[1:]) / np.timedelta64(1, "D")
        if np.all((gaps >= QUARTER_GAP_DAYS[0]) & (gaps <= QUARTER_GAP_DAYS[1])):
            return float(last_four.sum())
    return float(years.iloc[0])


def _growth(latest: float, prior: float) -> float:
    return latest / prior - 1.0 if prior > 0.0 else np.nan


def _revenue_growth(quarters: pd.Series, ends: pd.Series, years: pd.Series) -> float:
    """Latest quarter against the same quarter a year earlier, else year against year."""
    latest = float(quarters.iloc[0])
    if not np.isnan(latest) and pd.notna(ends.iloc[0]):
        age = (ends.iloc[0] - ends).dt.days
        match = quarters.notna() & ((age - YEAR_DAYS).abs() <= YEAR_TOLERANCE_DAYS)
        if match.any():
            closest = int(np.argmin(np.abs(age[match].to_numpy() - YEAR_DAYS)))
            return _growth(latest, float(quarters[match].iloc[closest]))
    return _growth(float(years.iloc[0]), float(years.iloc[1]))


def _company_signals(accounts: Accounts, names: list[str]) -> pd.DataFrame:
    quarter_ends = accounts.quarterly("period_end")
    quarter_income = accounts.quarterly("net_income")
    quarter_revenue = accounts.quarterly("revenue")
    year_income = accounts.annual("net_income")
    year_revenue = accounts.annual("revenue")

    # Balance sheets: quarterly and annual periods stacked together.
    ends = pd.concat([quarter_ends, accounts.annual("period_end")], ignore_index=True)
    equity = pd.concat([accounts.quarterly("equity"), accounts.annual("equity")], ignore_index=True)
    # One missing debt item counts as zero; NaN only if both are missing.
    debt = pd.concat(
        [
            accounts.quarterly("debt_current").add(accounts.quarterly("debt_long"), fill_value=0.0),
            accounts.annual("debt_current").add(accounts.annual("debt_long"), fill_value=0.0),
        ],
        ignore_index=True,
    )

    rows: dict[str, dict[str, float]] = {}
    for name in names:
        income = _earnings(quarter_income[name], quarter_ends[name], year_income[name])
        book = _latest(equity[name], ends[name])
        owed = _latest(debt[name], ends[name])
        value = float(accounts.market_cap.get(name, np.nan))
        rows[name] = {
            "pe": value / income if income > 0.0 and value > 0.0 else np.nan,
            "roe": income / book if book > 0.0 else np.nan,
            "growth": _revenue_growth(quarter_revenue[name], quarter_ends[name], year_revenue[name]),
            "de": owed / book if book > 0.0 else np.nan,
        }
    return pd.DataFrame.from_dict(rows, orient="index", columns=COMPANY_SIGNALS).astype(float)


def _zscores(raw: pd.Series) -> pd.Series:
    """Clip at the 1st and 99th percentiles, then standardise (0 where impossible)."""
    clipped = raw.clip(lower=raw.quantile(LOWER_PCT), upper=raw.quantile(UPPER_PCT))
    if not clipped.max() > clipped.min():
        return pd.Series(0.0, index=raw.index)
    return ((clipped - clipped.mean()) / clipped.std(ddof=1)).fillna(0.0)


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = RETURN_DAYS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        names = _eligible(prices)
        if ctx.accounts is None or len(names) < TOP_N:
            return {}

        window = prices[names].iloc[-(RETURN_DAYS + 1):]
        daily = window.pct_change(fill_method=None).iloc[1:]

        signals = _company_signals(ctx.accounts, names)
        signals = signals.replace([np.inf, -np.inf], np.nan)
        signals = signals.fillna(signals.median())
        signals["vol"] = daily.std(ddof=1) * np.sqrt(RETURN_DAYS)
        signals["mom"] = window.iloc[-1] / window.iloc[0] - 1.0

        score = sum(sign * _zscores(signals[key]) for key, sign in SCORE_SIGNS.items()) / len(SCORE_SIGNS)
        momentum = _zscores(signals["mom"])

        ranked = sorted(names, key=lambda name: (-float(score[name]), -float(momentum[name]), name))
        return {name: 1.0 / TOP_N for name in ranked[:TOP_N]}
