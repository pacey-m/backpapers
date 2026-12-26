"""Volatility-conditioned currency carry (flight to fundamentals).

Paper: Filippou, I., Rapach, D. E., Taylor, M. and Zhou, G. (2026), "Economic
Fundamentals and Short-Run Exchange Rate Prediction: A Machine-Learning
Perspective", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109026103391

Rules (meta.json "rules"):
1. Universe: the nine currencies EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK and SEK,
   each against USD. All signals are written for the foreign currency: its price
   in US dollars is the pair close for EUR_USD, GBP_USD, AUD_USD and NZD_USD,
   and 1 divided by the pair close for the USD_xxx pairs.
2. Decide on the last session of each month, using only the data up to that date.
   Daily returns are log changes of the dollar price of each currency. Use every
   complete calendar month of daily returns in the price window (drop a partial
   first month). If fewer than 24 months are available, hold nothing.
3. Interest differential d_i: the foreign annual interest rate minus the US rate
   on the decision date, as a decimal (the engine's pair rate difference, with
   its sign flipped for the USD_xxx pairs).
4. Global FX volatility: for each day take the average across the nine
   currencies of the absolute daily log return, then average these daily values
   within each month. Fit by OLS, over all available months, an AR(1) with
   intercept. z_vol is the latest month's residual divided by the standard
   deviation of all the residuals, clipped to -3 to +3.
5. Global FX correlation: for each month compute the correlation of daily returns
   for all 36 currency pairs of the nine currencies and average them. Take the
   residuals of an AR(1) with intercept fitted to this monthly series in the same
   way (not rescaled).
6. Idiosyncratic volatility: the dollar factor is the equal-weighted average
   daily return of the nine currencies. The carry factor is the average daily
   return of the two currencies with the highest d_i on the decision date minus
   that of the two with the lowest (the same two groups applied to every past
   day). Within each month regress each currency's daily returns on an intercept
   and both factors. IV is the square root of the sum of squared residuals for
   that month.
7. Interaction signal q_i: for each currency form, month by month, IV times that
   month's correlation residual. q_i is the latest value minus the currency's
   mean of this product over all available months, divided by its standard
   deviation, clipped to -3 to +3.
8. Expected one-month excess return of being long currency i:
   mu_i = (d_i / 12) * (1 - z_vol) + 0.0013 * q_i.
9. Covariance matrix: monthly log returns of each currency from month-end closes;
   exponentially weighted average of their cross-products with zero mean and a
   decay factor of 0.92 (weight 0.92^k for the month k months before the latest,
   weights normalised to sum to 1), using all available months.
10. Weights: maximise w'mu - 2.5 * w'Cov*w (risk aversion 5) subject to
    -0.5 <= w_i <= 0.5. Any remainder is implicitly in US dollars.
11. If the sum of absolute weights exceeds 2, scale all weights down
    proportionally so that it equals 2.
12. A long foreign currency position is a positive weight in the EUR, GBP, AUD
    and NZD pairs and a negative weight in the USD_JPY, USD_CHF, USD_CAD,
    USD_NOK and USD_SEK pairs. Hold until the next month-end.

Implementation notes
* lookback = 700 weekdays (about 32 months). The calendar month of the first
  price row is always dropped, because its first return needs an earlier close.
* If the decision date is not a month-end (the engine's forced initial
  decision), its unfinished month is not a complete month and is dropped too.
  d_i is still taken on the decision date.
* A monthly log return from month-end closes equals the sum of that month's
  daily log returns, which is how it is computed here.
* A currency with a missing rate or an incomplete price history is left out of
  every calculation and gets zero weight. With fewer than four usable
  currencies the two-against-two carry factor cannot be formed: hold nothing.
* The carry groups come from one ranking by d_i (highest first, ties in universe
  order): the first two and the last two.
* Standard deviations use ddof=1; a zero standard deviation gives z or q = 0.
* q_i uses the months that have a correlation residual (all but the first).
* The box-constrained problem is solved by cyclic coordinate descent from zero.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    "EUR_USD",
    "GBP_USD",
    "AUD_USD",
    "NZD_USD",
    "USD_JPY",
    "USD_CHF",
    "USD_CAD",
    "USD_NOK",
    "USD_SEK",
]
MIN_MONTHS = 24
MIN_CURRENCIES = 4
CARRY_GROUP = 2
Z_CLIP = 3.0
Q_COEF = 0.0013
DECAY = 0.92
RISK_AVERSION = 5.0
BOUND = 0.5
MAX_GROSS = 2.0
TOLERANCE = 1e-10
MAX_SWEEPS = 2000


def _direction(pair: str) -> float:
    """+1 if the foreign currency is the base of the pair, -1 if USD is."""
    return 1.0 if pair.endswith("_USD") else -1.0


def _ar1_residuals(series: np.ndarray) -> np.ndarray:
    design = np.column_stack([np.ones(len(series) - 1), series[:-1]])
    coef = np.linalg.lstsq(design, series[1:], rcond=None)[0]
    return series[1:] - design @ coef


def _mean_correlation(daily: np.ndarray) -> float:
    corr = pd.DataFrame(daily).corr().to_numpy()
    values = corr[np.triu_indices(corr.shape[0], k=1)]
    values = values[np.isfinite(values)]
    return float(values.mean()) if values.size else 0.0


def _solve_box(mu: np.ndarray, cov: np.ndarray) -> np.ndarray:
    w = np.zeros(len(mu))
    for _ in range(MAX_SWEEPS):
        largest_change = 0.0
        for i in range(len(mu)):
            variance = cov[i, i]
            if variance <= 0.0:
                continue
            others = float(cov[i] @ w) - variance * w[i]
            target = (mu[i] - RISK_AVERSION * others) / (RISK_AVERSION * variance)
            new = min(max(float(target), -BOUND), BOUND)
            largest_change = max(largest_change, abs(new - w[i]))
            w[i] = new
        if largest_change < TOLERANCE:
            break
    return w


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {pair: 0.0 for pair in PAIRS}

        # Currencies with a known rate and a full price history.
        names: list[str] = []
        rates: list[float] = []
        dollar_logs: list[np.ndarray] = []
        for pair in PAIRS:
            rate = ctx.carry.get(pair)
            if rate is None or not math.isfinite(rate):
                continue
            close = prices[pair].to_numpy(dtype=float)
            if not (np.isfinite(close).all() and (close > 0.0).all()):
                continue
            names.append(pair)
            rates.append(_direction(pair) * float(rate))
            # log(1 / close) = -log(close) for the USD_xxx pairs.
            dollar_logs.append(_direction(pair) * np.log(close))
        if len(names) < MIN_CURRENCIES:
            return flat

        # Daily log returns of the complete calendar months in the window.
        returns = np.diff(np.column_stack(dollar_logs), axis=0)
        periods = prices.index[1:].to_period("M")
        keep = np.asarray(periods > prices.index[0].to_period("M"))
        if not ctx.is_month_end:
            keep = keep & np.asarray(periods < prices.index[-1].to_period("M"))
        returns = returns[keep]
        periods = periods[keep]
        months = periods.unique()
        if len(months) < MIN_MONTHS:
            return flat

        d = np.array(rates)

        # Factors for idiosyncratic volatility.
        ranked = np.argsort(-d, kind="stable")
        dollar_factor = returns.mean(axis=1)
        carry_factor = (
            returns[:, ranked[:CARRY_GROUP]].mean(axis=1)
            - returns[:, ranked[-CARRY_GROUP:]].mean(axis=1)
        )
        factors = np.column_stack([np.ones(len(returns)), dollar_factor, carry_factor])
        abs_return = np.abs(returns).mean(axis=1)

        global_vol: list[float] = []
        global_corr: list[float] = []
        idio_vol: list[np.ndarray] = []
        monthly: list[np.ndarray] = []
        for month in months:
            mask = np.asarray(periods == month)
            daily = returns[mask]
            global_vol.append(float(abs_return[mask].mean()))
            global_corr.append(_mean_correlation(daily))
            coef = np.linalg.lstsq(factors[mask], daily, rcond=None)[0]
            residual = daily - factors[mask] @ coef
            idio_vol.append(np.sqrt((residual ** 2).sum(axis=0)))
            monthly.append(daily.sum(axis=0))

        # Global FX volatility surprise.
        vol_resid = _ar1_residuals(np.array(global_vol))
        vol_std = float(vol_resid.std(ddof=1))
        z_vol = float(vol_resid[-1]) / vol_std if vol_std > 0.0 else 0.0
        z_vol = min(max(z_vol, -Z_CLIP), Z_CLIP)

        # Idiosyncratic volatility times the global correlation surprise.
        corr_resid = _ar1_residuals(np.array(global_corr))
        product = np.array(idio_vol)[1:] * corr_resid[:, None]
        spread = product.std(axis=0, ddof=1)
        deviation = product[-1] - product.mean(axis=0)
        q = np.divide(deviation, spread, out=np.zeros(len(names)), where=spread > 0.0)
        q = np.clip(q, -Z_CLIP, Z_CLIP)

        mu = (d / 12.0) * (1.0 - z_vol) + Q_COEF * q

        # Exponentially weighted, zero-mean covariance of monthly returns.
        monthly_returns = np.array(monthly)
        decay = DECAY ** np.arange(len(months) - 1, -1, -1, dtype=float)
        decay = decay / decay.sum()
        cov = (monthly_returns * decay[:, None]).T @ monthly_returns

        w = _solve_box(mu, cov)
        gross = float(np.abs(w).sum())
        if gross > MAX_GROSS:
            w = w * (MAX_GROSS / gross)

        result = dict(flat)
        for pair, weight in zip(names, w):
            result[pair] = _direction(pair) * float(weight)
        return result
