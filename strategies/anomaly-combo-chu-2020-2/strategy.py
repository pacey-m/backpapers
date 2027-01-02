"""Eleven-anomaly combined decile long-short on S&P 500 stocks.

Paper: Chu, Y., Hirshleifer, D. A. and Ma, L. (2020), "The Causal Effect of Limits
to Arbitrage on Asset Pricing Anomalies", The Journal of Finance.
doi:10.1111/jofi.12947

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members on that date. Each
   of the eleven signals below is sorted separately into ten equal-count groups
   among the stocks that have a valid value for it. Positions are held for one
   month, until the next month-end rebalance.
2. For each signal, buy the decile that past research says performs best and short
   the decile it says performs worst. Best means: high for momentum, gross
   profitability and return on assets; low for asset growth, investment to assets,
   net operating assets, accruals, net stock issues, composite equity issues,
   failure probability and O-score.
3. Inside each decile, a stock's weight is proportional to its gross return over
   the month just ended (month-end close divided by the previous month-end close).
   Scale each long decile to sum to +1 and each short decile to sum to -1.
4. Timing of annual accounts (gross profitability, asset growth, investment to
   assets, net operating assets, accruals, net stock issues): from the end-of-June
   decision of year t to the end-of-May decision of year t+1, use the fiscal year
   that ended in calendar year t-1, with the fiscal year before it as the lag. Only
   filings made before the decision date are used.
5. Timing of quarterly accounts (return on assets, failure probability, O-score):
   use the latest filed fiscal quarter whose period ended at least three months
   before the decision date (our reading of a one-quarter lag), and earlier
   quarters counted back from that one.
6. Momentum: close at the end of the previous month divided by the close at the
   month-end eleven months before that, minus 1. This is the 11 months from t-12 to
   t-2 for holding month t, skipping the latest month.
7. Gross profitability: (revenue - cogs) / assets of the same fiscal year. If cogs
   is missing, use gross_profit / assets (our choice). Drop the stock if neither
   can be computed.
8. Asset growth: (assets this fiscal year - assets previous year) / assets previous
   year.
9. Investment to assets: (change in ppe_gross + change in inventory over the fiscal
   year) / previous-year assets. Missing inventory counts as 0 (our choice);
   missing ppe_gross drops the stock.
10. Return on assets: quarterly income_before_extraordinary / assets of the same
    quarter. If it is missing, use quarterly net_income (our choice).
11. Net operating assets: operating assets minus operating liabilities, divided by
    previous-year assets. Operating assets = assets - cash - short_investments.
    Operating liabilities = assets - debt_current - debt_long - minority_interest
    - equity, where equity is total stockholders' equity including preferred stock.
    Missing short_investments, debt items and minority_interest count as 0 (our
    choice); missing assets, cash or equity drops the stock.
12. Accruals: [(change in current_assets - change in (cash + short_investments))
    - (change in current_liabilities - change in debt_current - change in
    tax_payable) - depreciation] / previous-year assets. Missing short_investments,
    debt_current and tax_payable count as 0 (our choice); if current assets,
    current liabilities, cash or depreciation is missing, drop the stock.
13. Net stock issues: natural log of split-adjusted shares in the fiscal year minus
    the same in the previous fiscal year, using the annual shares item. A
    year-on-year share ratio within 5% of 1.5, 2, 3, 4, 5, 7, 10 or 20, or of one
    of their inverses, is treated as a split and divided out (our choice).
14. Composite equity issues, the five-year growth of market equity not explained by
    stock returns: approximated (our choice) as the summed log changes in
    split-adjusted annual shares over the five fiscal years up to the latest filed
    one (splits removed as for net stock issues), minus the dividends paid in those
    five years divided by today's market value. Missing dividends count as 0.
    Stocks without six fiscal years of shares are dropped.
15. Failure probability (Campbell, Hilscher and Szilagyi): FP = -9.16 - 20.26
    NIMTAAVG + 1.42 TLMTA - 7.13 EXRETAVG + 1.41 SIGMA - 0.045 RSIZE - 2.13
    CASHMTA + 0.075 MB - 0.058 PRICE. Variables follow that study. NIMTA is
    quarterly net_income / (market equity + liabilities), and NIMTAAVG weights the
    last four quarters in proportion to 1, 1/2, 1/4, 1/8. TLMTA is liabilities /
    (market equity + liabilities) and CASHMTA is (cash + short_investments) / the
    same denominator. EXRETAVG weights the last 12 monthly log returns in excess of
    the S&P 500 by 2^(-k/3), k = 0 for the latest, with the weights summing to 1.
    SIGMA is sqrt(252 / (N-1) x sum of squared daily returns) over the last 3
    months. RSIZE is log(market equity / total market equity of the members). MB is
    market equity / (equity + 0.1 x (market equity - equity)). PRICE is
    log(min(share price, 15)). Each input is cut to its cross-sectional 5th-95th
    percentile range (our choice).
16. O-score: OS = -1.32 - 0.407 log(ADJ) + 6.03 TLTA - 1.43 WCTA + 0.076 CLCA
    - 1.72 OENEG - 2.37 NITA - 1.83 FUTL + 0.285 INTWO - 0.521 CHIN, on quarterly
    data. ADJ = assets + 0.1 x (market equity - equity). TLTA = (debt_current +
    debt_long) / ADJ. WCTA = (current_assets - current_liabilities) / ADJ. CLCA =
    current_liabilities / current_assets. OENEG = 1 if liabilities exceed assets,
    else 0. NITA = net_income / ADJ. FUTL = pretax_income / liabilities. INTWO = 1
    if net_income was negative in both of the last two quarters, else 0. CHIN =
    (NI_t - NI_t-1) / (|NI_t| + |NI_t-1|) with quarterly net_income. Missing debt
    items count as 0 (our choice); any other missing input drops the stock.
17. Combine the eleven long-short portfolios with equal weight (1/11 each) and net
    the positions stock by stock, so gross exposure is at most 2. If a signal has
    fewer than 50 valid stocks on a date, leave it out that month and average the
    rest (our choice).

Implementation notes
* A decile is floor(n/10) stocks from each end, with ties broken by ticker. A stock
  without both month-end closes is removed from its decile before scaling.
* Month-end closes are the last close of each calendar month. At the forced first
  decision (not a month-end) the latest close stands in for the current month-end.
* Annual fiscal year: Y = decision year - 1 from June, else decision year - 2. The
  latest fiscal year ending in calendar year Y is used, and the row before it.
* A missing quarterly "liabilities" is replaced by assets - equity -
  minority_interest (missing minority_interest = 0).
* Share counts are taken as reported, so the split rule (13) is applied to them.
* "equity" is taken to include preferred stock.
* NIMTA uses each quarter's own liabilities and the market equity at that quarter's
  end: today's market value x close at the quarter end / close today (today's value
  if there is no price that far back). NIMTAAVG needs the latest quarter and
  renormalises the weights over the quarters available.
* TLMTA, CASHMTA, MB and RSIZE use today's market value.
* The S&P 500 return is left out of EXRETAVG: it is the same for every stock, so it
  does not change the ranking. All 12 monthly returns are required.
* "Last 3 months" for SIGMA is the last 63 daily returns.
* PRICE's share price is market value / latest filed shares (quarterly, else
  annual).
* Ratios with a zero or negative denominator are treated as missing.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_STOCKS = 50
DECILES = 10
QUARTER_LAG_MONTHS = 3
ANNUAL_SWITCH_MONTH = 6
CEI_YEARS = 5
NIMTA_QUARTERS = 4
RETURN_MONTHS = 12
SIGMA_DAYS = 63
PRICE_CAP = 15.0
SPLIT_FACTORS = (1.5, 2.0, 3.0, 4.0, 5.0, 7.0, 10.0, 20.0)
SPLIT_TOLERANCE = 0.05
MAX_GROSS = 2.0 - 1e-9  # guards against floating-point rounding above 2


def _first_row(match: np.ndarray) -> np.ndarray:
    """Per column, the first (latest) row that matches, or -1."""
    return np.where(match.any(axis=0), match.argmax(axis=0), -1)


def _pick(table: pd.DataFrame, base: np.ndarray, offset: int, missing: object) -> np.ndarray:
    """Per column, the value ``offset`` rows before (older than) row ``base``."""
    values = table.to_numpy()
    rows = base + offset
    cols = np.flatnonzero((base >= 0) & (rows < values.shape[0]))
    out = np.full(base.size, missing, dtype=values.dtype)
    out[cols] = values[rows[cols], cols]
    return out


def _positive(x: pd.Series) -> pd.Series:
    return x.where(x > 0)


def _log_share_change(now: pd.Series, before: pd.Series) -> pd.Series:
    ratio = _positive(now) / _positive(before)
    adjusted = ratio.copy()
    for factor in SPLIT_FACTORS:
        for split in (factor, 1.0 / factor):
            is_split = (ratio / split - 1.0).abs() <= SPLIT_TOLERANCE
            adjusted = adjusted.mask(is_split, ratio / split)
    return np.log(adjusted)


def _winsorise(x: pd.Series) -> pd.Series:
    x = x.replace([np.inf, -np.inf], np.nan)
    return x.clip(lower=x.quantile(0.05), upper=x.quantile(0.95))


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 450

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        accounts = ctx.accounts
        tickers = list(accounts.tickers)
        closes = prices.reindex(columns=tickers)
        month_end = closes.groupby(closes.index.to_period("M")).last()

        signals = self._annual_signals(ctx, tickers)
        signals.append((month_end.iloc[-2] / month_end.iloc[-13] - 1.0, True))  # momentum
        signals.append((self._composite_issues(ctx, tickers), False))
        signals.extend(self._quarterly_signals(ctx, tickers, closes, month_end))

        gross_return = (month_end.iloc[-1] / month_end.iloc[-2]).replace([np.inf, -np.inf], np.nan)
        total = pd.Series(0.0, index=tickers)
        used = 0
        for signal, high_is_best in signals:
            valid = signal.replace([np.inf, -np.inf], np.nan).dropna().sort_index()
            if len(valid) < MIN_STOCKS:
                continue
            size = len(valid) // DECILES
            high = valid.nlargest(size, keep="first").index
            low = valid.nsmallest(size, keep="first").index
            long_names, short_names = (high, low) if high_is_best else (low, high)
            long_leg = gross_return.reindex(long_names).dropna()
            short_leg = gross_return.reindex(short_names).dropna()
            if long_leg.empty or short_leg.empty:
                continue
            total = total.add(long_leg / long_leg.sum(), fill_value=0.0)
            total = total.sub(short_leg / short_leg.sum(), fill_value=0.0)
            used += 1

        if used == 0:
            return {}
        total = total / used
        exposure = float(total.abs().sum())
        if exposure > MAX_GROSS:
            total = total * (MAX_GROSS / exposure)
        return {t: float(w) for t, w in total.items() if w != 0.0}

    def _annual_signals(self, ctx: Context, tickers: list[str]) -> list[tuple[pd.Series, bool]]:
        accounts = ctx.accounts
        year = ctx.date.year - (1 if ctx.date.month >= ANNUAL_SWITCH_MONTH else 2)
        ends = accounts.annual("period_end").to_numpy(dtype="datetime64[ns]")
        base = _first_row(ends.astype("datetime64[Y]").astype(np.int64) == year - 1970)

        def get(item: str, lag: int = 0) -> pd.Series:
            return pd.Series(_pick(accounts.annual(item), base, lag, np.nan), index=tickers)

        assets = get("assets")
        assets_before = _positive(get("assets", 1))

        gross_profit = (get("revenue") - get("cogs")).fillna(get("gross_profit"))
        profitability = gross_profit / _positive(assets)

        asset_growth = (assets - assets_before) / assets_before

        investment = (
            get("ppe_gross") - get("ppe_gross", 1)
            + get("inventory").fillna(0.0) - get("inventory", 1).fillna(0.0)
        ) / assets_before

        operating_assets = assets - get("cash") - get("short_investments").fillna(0.0)
        operating_liabilities = (
            assets
            - get("debt_current").fillna(0.0)
            - get("debt_long").fillna(0.0)
            - get("minority_interest").fillna(0.0)
            - get("equity")
        )
        net_operating_assets = (operating_assets - operating_liabilities) / assets_before

        def change(item: str) -> pd.Series:
            return get(item) - get(item, 1)

        def change_or_zero(item: str) -> pd.Series:
            return get(item).fillna(0.0) - get(item, 1).fillna(0.0)

        accruals = (
            (change("current_assets") - change("cash") - change_or_zero("short_investments"))
            - (change("current_liabilities") - change_or_zero("debt_current") - change_or_zero("tax_payable"))
            - get("depreciation")
        ) / assets_before

        stock_issues = _log_share_change(get("shares"), get("shares", 1))

        return [
            (profitability, True),
            (asset_growth, False),
            (investment, False),
            (net_operating_assets, False),
            (accruals, False),
            (stock_issues, False),
        ]

    def _composite_issues(self, ctx: Context, tickers: list[str]) -> pd.Series:
        accounts = ctx.accounts
        shares = accounts.annual("shares").reindex(range(CEI_YEARS + 1))
        issued = pd.Series(0.0, index=tickers)
        for lag in range(CEI_YEARS):
            issued = issued + _log_share_change(shares.iloc[lag], shares.iloc[lag + 1])
        dividends = accounts.annual("dividends").reindex(range(CEI_YEARS)).abs().fillna(0.0).sum()
        market_equity = _positive(accounts.market_cap.reindex(tickers))
        return issued - dividends / market_equity

    def _quarterly_signals(
        self, ctx: Context, tickers: list[str], closes: pd.DataFrame, month_end: pd.DataFrame
    ) -> list[tuple[pd.Series, bool]]:
        accounts = ctx.accounts
        cutoff = (ctx.date - pd.DateOffset(months=QUARTER_LAG_MONTHS)).to_datetime64()
        period_end = accounts.quarterly("period_end")
        base = _first_row(period_end.to_numpy(dtype="datetime64[ns]") <= cutoff)

        def get(item: str, back: int = 0) -> pd.Series:
            return pd.Series(_pick(accounts.quarterly(item), base, back, np.nan), index=tickers)

        def liabilities_of(back: int) -> pd.Series:
            implied = get("assets", back) - get("equity", back) - get("minority_interest", back).fillna(0.0)
            return get("liabilities", back).fillna(implied)

        market_equity = _positive(accounts.market_cap.reindex(tickers))
        assets = get("assets")
        equity = get("equity")
        liabilities = liabilities_of(0)
        net_income = get("net_income")
        net_income_before = get("net_income", 1)
        current_assets = get("current_assets")
        current_liabilities = get("current_liabilities")

        # Return on assets
        roa = get("income_before_extraordinary").fillna(net_income) / _positive(assets)

        # Failure probability
        filled = closes.ffill()
        filled_values = filled.to_numpy(dtype=float)
        dates = closes.index.to_numpy(dtype="datetime64[ns]")
        today = filled.iloc[-1]
        columns = np.arange(len(tickers))

        weighted_sum = pd.Series(0.0, index=tickers)
        weight_total = pd.Series(0.0, index=tickers)
        latest_known = pd.Series(False, index=tickers)
        for back in range(NIMTA_QUARTERS):
            ends = _pick(period_end, base, back, np.datetime64("NaT", "ns"))
            rows = np.searchsorted(dates, ends, side="right") - 1
            then = np.where(rows >= 0, filled_values[np.maximum(rows, 0), columns], np.nan)
            price_ratio = (pd.Series(then, index=tickers) / today).replace([np.inf, -np.inf], np.nan).fillna(1.0)
            nimta = get("net_income", back) / _positive(market_equity * price_ratio + liabilities_of(back))
            weight = 0.5 ** back
            weighted_sum = weighted_sum + weight * nimta.fillna(0.0)
            weight_total = weight_total + weight * nimta.notna().astype(float)
            if back == 0:
                latest_known = nimta.notna()
        nimta_avg = (weighted_sum / _positive(weight_total)).where(latest_known)

        firm_value = _positive(market_equity + liabilities)
        tlmta = liabilities / firm_value
        cash_mta = (get("cash") + get("short_investments").fillna(0.0)) / firm_value

        monthly = month_end.iloc[-(RETURN_MONTHS + 1):]
        log_returns = np.log(monthly / monthly.shift(1)).iloc[1:]
        decay = 2.0 ** (-np.arange(RETURN_MONTHS - 1, -1, -1) / 3.0)  # oldest first
        decay = decay / decay.sum()
        exret_avg = log_returns.mul(decay, axis=0).sum(min_count=RETURN_MONTHS)

        recent = closes.iloc[-(SIGMA_DAYS + 1):]
        daily = (recent / recent.shift(1) - 1.0).iloc[1:]
        count = daily.count()
        sigma = np.sqrt(252.0 / (count - 1).where(count > 1) * (daily ** 2).sum(min_count=1))

        rsize = np.log(market_equity / market_equity.sum())
        market_to_book = market_equity / _positive(equity + 0.1 * (market_equity - equity))

        shares_now = pd.Series(accounts.quarterly("shares").iloc[0], index=tickers).fillna(
            accounts.annual("shares").iloc[0]
        )
        share_price = market_equity / _positive(shares_now)
        log_price = np.log(_positive(share_price).clip(upper=PRICE_CAP))

        failure = (
            -9.16
            - 20.26 * _winsorise(nimta_avg)
            + 1.42 * _winsorise(tlmta)
            - 7.13 * _winsorise(exret_avg)
            + 1.41 * _winsorise(sigma)
            - 0.045 * _winsorise(rsize)
            - 2.13 * _winsorise(cash_mta)
            + 0.075 * _winsorise(market_to_book)
            - 0.058 * _winsorise(log_price)
        )

        # O-score
        adjusted_assets = _positive(assets + 0.1 * (market_equity - equity))
        tlta = (get("debt_current").fillna(0.0) + get("debt_long").fillna(0.0)) / adjusted_assets
        wcta = (current_assets - current_liabilities) / adjusted_assets
        clca = current_liabilities / _positive(current_assets)
        oeneg = (liabilities > assets).astype(float)
        nita = net_income / adjusted_assets
        futl = get("pretax_income") / _positive(liabilities)
        intwo = ((net_income < 0) & (net_income_before < 0)).astype(float)
        chin = (net_income - net_income_before) / _positive(net_income.abs() + net_income_before.abs())
        o_score = (
            -1.32
            - 0.407 * np.log(adjusted_assets)
            + 6.03 * tlta
            - 1.43 * wcta
            + 0.076 * clca
            - 1.72 * oeneg
            - 2.37 * nita
            - 1.83 * futl
            + 0.285 * intwo
            - 0.521 * chin
        )

        return [(roa, True), (failure, False), (o_score, False)]
