"""Combined anomaly long-short (ten of eleven anomalies) on S&P 500 stocks.

Paper: Chu, Y., Hirshleifer, D. A. and Ma, L. (2020), "The Causal Effect of
Limits to Arbitrage on Asset Pricing Anomalies", The Journal of Finance.
doi:10.1111/jofi.12947

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members of that date. For
   each of the ten characteristics below, build a separate long-short portfolio
   from the members for which the characteristic can be computed. Skip a
   characteristic for that month if fewer than 50 members have a value.
2. Annual-data characteristics (gross profitability, asset growth, investment to
   assets, net operating assets, accruals, net stock issues): for a holding month
   from July of year Y to June of year Y+1, use the fiscal year that ended in
   calendar year Y-1. "Previous year" is the fiscal year before that one.
3. Quarterly-data characteristics (return on assets, O-score, failure
   probability): use the latest filed fiscal quarter whose period ended at least
   3 months before the decision date. Earlier quarters are counted back from it.
   Market value and prices are those of the decision date.
4. Momentum (long high): month-end close of the month before the current one,
   divided by the month-end close 12 months before the current one, minus 1.
5. Gross profitability (long high): (revenue - cogs) / assets. If cogs is
   missing use gross_profit / assets; if both are missing leave the stock out.
6. Asset growth (long low): (assets - previous assets) / previous assets.
7. Investment to assets (long low): (change in ppe_gross + change in inventory)
   / previous assets. Missing inventory counts as 0; missing ppe_gross leaves
   the stock out.
8. Return on assets (long high): quarterly income_before_extraordinary / assets
   of the same quarter; net_income if the former is missing.
9. Net operating assets (long low): (operating assets - operating liabilities) /
   previous assets. Operating assets = assets - cash - short_investments.
   Operating liabilities = assets - debt_current - debt_long - minority_interest
   - equity. Missing short_investments, debt or minority interest count as 0;
   missing assets, cash or equity leave the stock out.
10. Accruals (long low): [(chg current_assets - chg (cash + short_investments))
    - (chg current_liabilities - chg debt_current - chg tax_payable)
    - depreciation] / previous assets. Missing short_investments, debt_current
    or tax_payable count as 0; missing current_assets, cash, current_liabilities
    or depreciation leave the stock out.
11. Net stock issues (long low): ln(split-adjusted shares) - ln(previous
    split-adjusted shares). With q the ratio of the raw counts: if q >= 1.4 or
    q <= 0.7 and q lies within 5% of a split factor f in {1.5, 2, 3, 4, 5, 6, 7,
    8, 10, 15, 20, 25, 50} or 1/f, divide q by that factor; the signal is ln q.
12. O-score (long low): -1.32 - 0.407 ln(ADJ) + 6.03 TLTA - 1.43 WCTA
    + 0.076 CLCA - 1.72 OENEG - 2.37 NITA - 1.83 FUTL + 0.285 INTWO - 0.521 CHIN.
    ADJ = assets + 0.1 (market value - equity). TLTA = (debt_current +
    debt_long)/ADJ. WCTA = (current_assets - current_liabilities)/ADJ. CLCA =
    current_liabilities/current_assets. OENEG = 1 if liabilities > assets.
    NITA = quarterly net_income/ADJ. FUTL = quarterly pretax_income/liabilities.
    INTWO = 1 if net_income was negative in both of the last two quarters. CHIN =
    (NI - prior NI)/(|NI| + |prior NI|).
13. Failure probability (long low): FP = -9.16 - 20.26 NIMTAAVG + 1.42 TLMTA
    - 7.13 EXRETAVG + 1.41 SIGMA - 0.045 RSIZE - 2.13 CASHMTA + 0.075 MB
    - 0.058 PRICE. phi = 2^(-1/3), ME = market value. NIMTA = quarterly
    net_income/(ME at that quarter end + liabilities). NIMTAAVG =
    (1-phi^3)/(1-phi^12) (NIMTA1 + phi^3 NIMTA2 + phi^6 NIMTA3 + phi^9 NIMTA4).
    EXRET = monthly ln(1+stock return) - ln(1+S&P 500 return). EXRETAVG =
    (1-phi)/(1-phi^12) sum_{k=0..11} phi^k EXRET_k. TLMTA =
    liabilities/(ME + liabilities). CASHMTA = (cash + short_investments)/(ME +
    liabilities). SIGMA = sqrt(252 sum r^2/(N-1)) over the last 63 sessions.
    RSIZE = ln(ME / summed ME of all members). MB = ME/(equity + 0.1 (ME -
    equity)), a non-positive denominator replaced by 1 dollar. PRICE =
    ln(min(share price, 15)). Each of the eight variables is clipped to its 5th
    and 95th percentiles across members that month.
14. Sort the members with a value into deciles. Buy the decile expected to earn
    more and short the opposite one (k = floor(n/10) stocks each; ties broken by
    ticker).
15. Within each leg, weight stocks in proportion to their gross return over the
    month just ended. The long leg sums to +1 and the short leg to -1.
16. The final portfolio is the equal-weighted average of the K long-short
    portfolios available that month, netting positions. Hold to next month-end.

Implementation notes
* "^GSPC" is a signal only: weight 0, outside all sorts and the ME sum.
* Month-end closes are the last session of each calendar month in the window;
  the decision date is the current one. (At the engine's forced first decision,
  which is not a month-end, the latest close stands in for it.)
* A stock without this and last month's close cannot be weighted and is left out
  of every sort.
* The holding month is the month after the decision month.
* "At least 3 months before" is calendar arithmetic on the decision date. If the
  last session falls before the calendar month-end, a quarter ending on the
  month-end three months earlier does not yet qualify.
* ME at a past quarter end = current ME x adjusted close then / adjusted close
  now. Share price = current ME / latest filed share count.
* Missing liabilities = assets - equity - minority_interest (0 if missing).
* Where the rules are silent (O-score debt, CASHMTA short_investments), a missing
  debt item or short_investments counts as 0, as in rules 9 and 10.
* The summed ME is over member tickers, so a company with two share classes in
  the index enters it twice.
* Gross exposure is trimmed only if rounding pushes it above 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import Accounts, BaseStrategy, Context

INDEX = "^GSPC"
MIN_NAMES = 50
DECILES = 10
MAX_GROSS = 2.0
QUARTER_LAG_MONTHS = 3
MOMENTUM_MONTHS = 12
SIGMA_DAYS = 63
PHI = 2.0 ** (-1.0 / 3.0)
PRICE_CAP = 15.0
CLIP_LOW, CLIP_HIGH = 0.05, 0.95
SPLIT_FACTORS = (1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0, 15.0, 20.0, 25.0, 50.0)
SPLIT_TOLERANCE = 0.05
FP_INTERCEPT = -9.16
FP_COEFS = {
    "nimtaavg": -20.26, "tlmta": 1.42, "exretavg": -7.13, "sigma": 1.41,
    "rsize": -0.045, "cashmta": -2.13, "mb": 0.075, "price": -0.058,
}


def _first_row(mask: np.ndarray) -> np.ndarray:
    """Per column, the first (most recent) row where mask is True, else -1."""
    return np.where(mask.any(axis=0), mask.argmax(axis=0), -1)


def _pick(table: np.ndarray, start: np.ndarray, offset: int = 0) -> np.ndarray:
    """table[start + offset, column] per column; NaN where there is no such row."""
    out = np.full(table.shape[1], np.nan)
    rows = start + offset
    ok = (start >= 0) & (rows < table.shape[0])
    out[ok] = table[rows[ok], np.flatnonzero(ok)]
    return out


def _ratio(num: np.ndarray, den: np.ndarray) -> np.ndarray:
    """num / den, NaN where the denominator is missing, zero or negative."""
    return np.divide(num, den, out=np.full(den.shape, np.nan), where=den > 0)


def _zero(values: np.ndarray) -> np.ndarray:
    return np.where(np.isnan(values), 0.0, values)


def _log(values: np.ndarray) -> np.ndarray:
    return np.log(np.where(values > 0, values, np.nan))


def _split_adjusted(q: np.ndarray) -> np.ndarray:
    factors = np.array(SPLIT_FACTORS)
    targets = np.concatenate([factors, 1.0 / factors])
    gaps = np.abs(q[:, None] / targets - 1.0)
    nearest = gaps.argmin(axis=1)
    is_split = ((q >= 1.4) | (q <= 0.7)) & (gaps.min(axis=1) <= SPLIT_TOLERANCE)
    return np.where(is_split, q / targets[nearest], q)


def _annual_signals(a: Accounts, ctx: Context) -> list[tuple[np.ndarray, float]]:
    """(signal, direction) pairs; direction +1 = long high, -1 = long low."""
    holding = ctx.date.to_period("M") + 1
    july_year = holding.year if holding.month >= 7 else holding.year - 1
    ends = a.annual("period_end").to_numpy().astype("datetime64[Y]")
    now = _first_row(ends.astype(np.int64) + 1970 == july_year - 1)

    def cur(item: str) -> np.ndarray:
        return _pick(a.annual(item).to_numpy(dtype=float), now)

    def prev(item: str) -> np.ndarray:
        return _pick(a.annual(item).to_numpy(dtype=float), now, 1)

    assets, assets_prev = cur("assets"), prev("assets")

    cogs = cur("cogs")
    profit = np.where(np.isnan(cogs), cur("gross_profit"), cur("revenue") - cogs)
    gross_profitability = _ratio(profit, assets)

    asset_growth = _ratio(assets - assets_prev, assets_prev)

    investment = _ratio(
        cur("ppe_gross") - prev("ppe_gross") + _zero(cur("inventory")) - _zero(prev("inventory")),
        assets_prev,
    )

    operating_assets = assets - cur("cash") - _zero(cur("short_investments"))
    operating_liabilities = (assets - _zero(cur("debt_current")) - _zero(cur("debt_long"))
                             - _zero(cur("minority_interest")) - cur("equity"))
    noa = _ratio(operating_assets - operating_liabilities, assets_prev)

    d_current_assets = cur("current_assets") - prev("current_assets")
    d_cash = (cur("cash") + _zero(cur("short_investments"))
              - prev("cash") - _zero(prev("short_investments")))
    d_current_liabilities = cur("current_liabilities") - prev("current_liabilities")
    d_debt = _zero(cur("debt_current")) - _zero(prev("debt_current"))
    d_tax = _zero(cur("tax_payable")) - _zero(prev("tax_payable"))
    accruals = _ratio(
        (d_current_assets - d_cash) - (d_current_liabilities - d_debt - d_tax) - cur("depreciation"),
        assets_prev,
    )

    share_ratio = _ratio(cur("shares"), prev("shares"))
    net_issues = _log(_split_adjusted(share_ratio))

    return [
        (gross_profitability, 1.0),
        (asset_growth, -1.0),
        (investment, -1.0),
        (noa, -1.0),
        (accruals, -1.0),
        (net_issues, -1.0),
    ]


def _quarterly_signals(
    a: Accounts, ctx: Context, closes: pd.DataFrame, month_end: pd.DataFrame, index_month_end: pd.Series,
) -> list[tuple[np.ndarray, float]]:
    cutoff = ctx.date - pd.DateOffset(months=QUARTER_LAG_MONTHS)
    if ctx.date.is_month_end:
        cutoff = cutoff + pd.offsets.MonthEnd(0)
    ends = a.quarterly("period_end").to_numpy().astype("datetime64[D]")
    latest = _first_row(~np.isnat(ends) & (ends <= cutoff.to_datetime64().astype("datetime64[D]")))

    def q(item: str, back: int = 0) -> np.ndarray:
        return _pick(a.quarterly(item).to_numpy(dtype=float), latest, back)

    def liabilities(back: int = 0) -> np.ndarray:
        reported = q("liabilities", back)
        implied = q("assets", back) - q("equity", back) - _zero(q("minority_interest", back))
        return np.where(np.isnan(reported), implied, reported)

    market = a.market_cap.reindex(list(a.tickers)).to_numpy(dtype=float)
    market = np.where(market > 0, market, np.nan)
    assets, equity, liab = q("assets"), q("equity"), liabilities()
    net_income, net_income_prior = q("net_income"), q("net_income", 1)

    # Return on assets
    income = q("income_before_extraordinary")
    income = np.where(np.isnan(income), net_income, income)
    roa = _ratio(income, assets)

    # O-score
    adj = assets + 0.1 * (market - equity)
    adj = np.where(adj > 0, adj, np.nan)
    current_assets, current_liabilities = q("current_assets"), q("current_liabilities")
    tlta = _ratio(_zero(q("debt_current")) + _zero(q("debt_long")), adj)
    wcta = _ratio(current_assets - current_liabilities, adj)
    clca = _ratio(current_liabilities, current_assets)
    oeneg = np.where(liab > assets, 1.0, 0.0)
    nita = _ratio(net_income, adj)
    futl = _ratio(q("pretax_income"), liab)
    intwo = np.where((net_income < 0) & (net_income_prior < 0), 1.0, 0.0)
    scale = np.abs(net_income) + np.abs(net_income_prior)
    chin = np.divide(net_income - net_income_prior, scale, out=np.zeros(scale.shape), where=scale != 0)
    o_score = (-1.32 - 0.407 * _log(adj) + 6.03 * tlta - 1.43 * wcta + 0.076 * clca
               - 1.72 * oeneg - 2.37 * nita - 1.83 * futl + 0.285 * intwo - 0.521 * chin)

    # Failure probability
    prices_now = closes.to_numpy(dtype=float)
    sessions = closes.index.to_numpy().astype("datetime64[D]")
    columns = np.arange(prices_now.shape[1])
    weighted_nimta = np.zeros(len(columns))
    for back in range(4):
        quarter_end = _pick_dates(ends, latest, back)
        position = np.searchsorted(sessions, quarter_end, side="right") - 1
        known = ~np.isnat(quarter_end) & (position >= 0)
        then = np.where(known, prices_now[np.where(known, position, 0), columns], np.nan)
        market_then = market * _ratio(then, prices_now[-1])
        nimta = _ratio(q("net_income", back), market_then + liabilities(back))
        weighted_nimta = weighted_nimta + PHI ** (3 * back) * nimta
    nimtaavg = (1.0 - PHI ** 3) / (1.0 - PHI ** 12) * weighted_nimta

    stock_months = month_end.iloc[-13:].to_numpy(dtype=float)
    index_months = index_month_end.iloc[-13:].to_numpy(dtype=float)
    excess = (np.log(stock_months[1:] / stock_months[:-1])
              - np.log(index_months[1:] / index_months[:-1])[:, None])
    decay = PHI ** np.arange(11, -1, -1)  # oldest month first; the latest has weight 1
    exretavg = (1.0 - PHI) / (1.0 - PHI ** 12) * (decay[:, None] * excess).sum(axis=0)

    recent = prices_now[-(SIGMA_DAYS + 1):]
    daily = recent[1:] / recent[:-1] - 1.0
    sigma = np.sqrt(252.0 * (daily ** 2).sum(axis=0) / (SIGMA_DAYS - 1))

    book = equity + 0.1 * (market - equity)
    book = np.where(book <= 0, 1.0, book)
    shares_table = a.quarterly("shares").to_numpy(dtype=float)
    shares = _pick(shares_table, _first_row(np.isfinite(shares_table)))
    share_price = _ratio(market, shares)

    variables = pd.DataFrame(
        {
            "nimtaavg": nimtaavg,
            "tlmta": _ratio(liab, market + liab),
            "exretavg": exretavg,
            "sigma": sigma,
            "rsize": _log(market / np.nansum(market)),
            "cashmta": _ratio(q("cash") + _zero(q("short_investments")), market + liab),
            "mb": market / book,
            "price": _log(np.minimum(share_price, PRICE_CAP)),
        },
        index=list(a.tickers),
    ).replace([np.inf, -np.inf], np.nan)
    clipped = variables.clip(lower=variables.quantile(CLIP_LOW), upper=variables.quantile(CLIP_HIGH), axis=1)
    failure = FP_INTERCEPT + (clipped * pd.Series(FP_COEFS)).sum(axis=1, min_count=len(FP_COEFS))

    return [(roa, 1.0), (o_score, -1.0), (failure.to_numpy(dtype=float), -1.0)]


def _pick_dates(table: np.ndarray, start: np.ndarray, offset: int) -> np.ndarray:
    """Like _pick for a table of dates; NaT where there is no such row."""
    out = np.full(table.shape[1], np.datetime64("NaT"), dtype=table.dtype)
    rows = start + offset
    ok = (start >= 0) & (rows < table.shape[0])
    out[ok] = table[rows[ok], np.flatnonzero(ok)]
    return out


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS", "^GSPC"]
    rebalance = "M"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        accounts = ctx.accounts
        tickers = list(accounts.tickers)
        closes = prices.reindex(columns=tickers)
        is_month_end_row = ~prices.index.to_period("M").duplicated(keep="last")
        month_end = closes.loc[is_month_end_row]
        index_month_end = prices.loc[is_month_end_row, INDEX]

        gross_return = month_end.iloc[-1] / month_end.iloc[-2]
        momentum = month_end.iloc[-2] / month_end.iloc[-1 - MOMENTUM_MONTHS] - 1.0

        signals = [(momentum.to_numpy(dtype=float), 1.0)]
        signals += _annual_signals(accounts, ctx)
        signals += _quarterly_signals(accounts, ctx, closes, month_end, index_month_end)

        total = pd.Series(0.0, index=tickers)
        portfolios = 0
        for values, direction in signals:
            usable = np.isfinite(values) & np.isfinite(gross_return.to_numpy(dtype=float))
            score = direction * pd.Series(values, index=tickers)[usable]
            if len(score) < MIN_NAMES:
                continue
            k = len(score) // DECILES
            ordered = score.sort_index().sort_values(kind="stable")
            for leg, sign in ((ordered.index[-k:], 1.0), (ordered.index[:k], -1.0)):
                gains = gross_return.loc[leg]
                total.loc[leg] = total.loc[leg] + sign * gains / gains.sum()
            portfolios += 1

        if portfolios:
            total = total / portfolios
        exposure = float(total.abs().sum())
        if exposure > MAX_GROSS:
            total = total * (MAX_GROSS / exposure * (1.0 - 1e-12))
        return {t: float(total.get(t, 0.0)) for t in prices.columns}
