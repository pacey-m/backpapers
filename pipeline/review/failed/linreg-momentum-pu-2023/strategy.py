"""Own-momentum regression on futures (LinReg).

Paper: Pu, X., Roberts, S., Dong, X. and Zohren, S. (2023), "Network Momentum
across Asset Classes", arXiv:2308.11294 (the LinReg own-momentum comparison).

Rules (meta.json "rules"):
1. Trade 37 CME futures: BZ, CL, NG, RB, GC, SI, HG, PL, PA, ZC, ZS, ZW, KE, ZM,
   ZL, LE, HE, GF, KT, YO, CJ, TT, ES, NQ, RTY, YM, ZT, ZF, ZN, ZB, 6A, 6B, 6C,
   6E, 6J, 6M, 6S. Decide every session. A market takes part on a date only once
   all eight features below can be computed with full windows (our choice); N is
   the number of markets taking part that day.
2. For each market, take daily simple returns from the continuous series, and a
   price index compounded from those returns. The daily volatility is the
   exponentially weighted standard deviation of daily returns with a span of 60
   days.
3. Five return features: the return over the past 1, 21, 63, 126 and 252
   sessions, each divided by (daily volatility times the square root of the
   number of sessions in that return).
4. Three MACD features for the short/long scales (8,24), (16,48) and (32,96):
   take the difference between the short and long exponential moving averages of
   price (smoothing factor 1/scale), divide it by the 63-session rolling
   standard deviation of price, then divide that result by its own 252-session
   rolling standard deviation. The three are separate features; no
   position-scaling function is applied.
5. Limit outliers: clip each feature of each market to its exponentially
   weighted moving average plus or minus 5 exponentially weighted moving
   standard deviations (half-life 252 sessions), using only data up to that date.
6. Fit one ordinary least squares regression with an intercept, pooled over all
   markets and days with equal weight per observation. Inputs are the eight
   features of each market, standardised with the training sample's mean and
   standard deviation; the target is that market's next-day return divided by its
   daily volatility on the feature date.
7. Refit every 5 years on an expanding window. The first model uses ten calendar
   years of prices, 2012-2021 (the start of that span serves as feature warm-up):
   it is trained on all observations whose target return ends by 31 December 2021
   and used for decisions in 2022-2026. The next is trained through 2026 and used
   in 2027-2031, and so on. No positions are taken before the first model.
8. Forecast each market's next-day scaled return from its current features. Go
   long if the forecast is positive and short if it is negative (zero if it is
   exactly zero). There is no threshold, filter or stop.
9. Each market's weight is its sign times 0.15 divided by its annualised
   volatility (daily volatility times the square root of 252), divided by N.
   Weights are reset every session as notional exposure.
10. If the sum of absolute weights exceeds 2, scale all weights down
    proportionally so that it equals 2 (engine limit). No extra volatility
    target is applied to the portfolio as a whole.

Implementation notes
* The whole history is used (expanding = True). lookback = 2520 sessions, about
  ten years from 2012, so the backtest starts in January 2022.
* The first fit needs prices from 2012. The engine starts an expanding window on
  the first session on which every instrument is priced, so one late-listed
  market would shorten the training sample for all. If the window starts after
  2012, the strategy raises an error instead of fitting on the shorter sample.
* Everything is computed per market on its own non-missing sessions. Rows with
  any missing or infinite feature are dropped. A market with no price or no
  complete features on the decision date gets weight 0 and is not counted in N.
* The model is refitted from the data on every call (no cache, as the engine
  requires). All features use past data only and the training rows end at the
  cutoff, so every call in a five-year block fits the same model.
* Standard deviations used to standardise are population ones (the choice does
  not change the OLS forecast).
* Where the exponentially weighted standard deviation used for clipping is not
  yet defined, the feature is left unclipped.
* The gross cap is applied with a negligible margin so rounding cannot exceed 2.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY_START_YEAR = 2012
FIRST_TRADE_YEAR = 2022
REFIT_YEARS = 5
VOL_SPAN = 60
RETURN_HORIZONS = (1, 21, 63, 126, 252)
MACD_SCALES = ((8, 24), (16, 48), (32, 96))
PRICE_STD_WINDOW = 63
SIGNAL_STD_WINDOW = 252
CLIP_HALFLIFE = 252
CLIP_STDS = 5.0
TARGET_VOL = 0.15
DAYS_PER_YEAR = 252
MAX_GROSS = 2.0


def market_data(close: pd.Series) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Winsorised features (rows x 8), daily volatility and next-day scaled return."""
    returns = close.pct_change()
    level = (1.0 + returns.fillna(0.0)).cumprod()
    vol = returns.ewm(span=VOL_SPAN, min_periods=VOL_SPAN).std()

    columns: dict[str, pd.Series] = {}
    for horizon in RETURN_HORIZONS:
        past = level / level.shift(horizon) - 1.0
        columns[f"ret{horizon}"] = past / (vol * math.sqrt(horizon))
    price_std = level.rolling(PRICE_STD_WINDOW).std()
    for short, long in MACD_SCALES:
        short_mean = level.ewm(alpha=1.0 / short, adjust=False).mean()
        long_mean = level.ewm(alpha=1.0 / long, adjust=False).mean()
        q = ((short_mean - long_mean) / price_std).replace([np.inf, -np.inf], np.nan)
        columns[f"macd{short}"] = q / q.rolling(SIGNAL_STD_WINDOW).std()
    raw = pd.DataFrame(columns).replace([np.inf, -np.inf], np.nan)

    smooth = raw.ewm(halflife=CLIP_HALFLIFE)
    mean = smooth.mean().to_numpy()
    band = CLIP_STDS * smooth.std().to_numpy()
    values = raw.to_numpy()
    # Comparisons with NaN are False: missing values stay missing, and no band means no clipping.
    values = np.where(values > mean + band, mean + band, values)
    values = np.where(values < mean - band, mean - band, values)

    target = returns.shift(-1) / vol
    return values, vol.to_numpy(), target.to_numpy()


class Strategy(BaseStrategy):
    universe = [
        "BZ=F", "CL=F", "NG=F", "RB=F", "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F", "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F", "ES=F", "NQ=F", "RTY=F", "YM=F", "ZT=F",
        "ZF=F", "ZN=F", "ZB=F", "6A=F", "6B=F", "6C=F", "6E=F", "6J=F", "6M=F",
        "6S=F",
    ]
    rebalance = "D"
    lookback = 2520
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.year < FIRST_TRADE_YEAR:
            return {}
        if prices.index[0].year > HISTORY_START_YEAR:
            raise ValueError(
                f"price history starts {prices.index[0].date()}; the first fit needs it from {HISTORY_START_YEAR}"
            )

        blocks_done = (ctx.date.year - FIRST_TRADE_YEAR) // REFIT_YEARS
        cutoff_year = FIRST_TRADE_YEAR - 1 + REFIT_YEARS * blocks_done
        cutoff = pd.Timestamp(year=cutoff_year, month=12, day=31)

        train_x: list[np.ndarray] = []
        train_y: list[np.ndarray] = []
        live: list[tuple[str, np.ndarray, float]] = []
        for ticker in self.universe:
            close = prices[ticker].dropna()
            if len(close) < 2:
                continue
            features, vol, target = market_data(close)
            complete = np.isfinite(features).all(axis=1)

            # A row is trainable only if its target return ends on or before the cutoff.
            ends_in_sample = np.zeros(len(close), dtype=bool)
            ends_in_sample[:-1] = close.index[1:] <= cutoff
            rows = complete & ends_in_sample & np.isfinite(target)
            train_x.append(features[rows])
            train_y.append(target[rows])

            if close.index[-1] == prices.index[-1] and complete[-1] and vol[-1] > 0.0:
                live.append((ticker, features[-1], float(vol[-1])))

        result = {t: 0.0 for t in self.universe}
        if not live:
            return result

        x = np.vstack(train_x)
        y = np.concatenate(train_y)
        if len(y) <= x.shape[1]:
            return result
        x_mean = x.mean(axis=0)
        x_std = x.std(axis=0)
        x_std = np.where(x_std > 0.0, x_std, 1.0)
        design = np.column_stack([np.ones(len(y)), (x - x_mean) / x_std])
        beta = np.linalg.lstsq(design, y, rcond=None)[0]

        count = len(live)
        for ticker, current, daily_vol in live:
            forecast = beta[0] + float(np.dot((current - x_mean) / x_std, beta[1:]))
            annual_vol = daily_vol * math.sqrt(DAYS_PER_YEAR)
            result[ticker] = float(np.sign(forecast)) * TARGET_VOL / annual_vol / count

        gross = sum(abs(w) for w in result.values())
        if gross > MAX_GROSS:
            scale = (MAX_GROSS - 1e-9) / gross
            result = {t: w * scale for t, w in result.items()}
        return result
