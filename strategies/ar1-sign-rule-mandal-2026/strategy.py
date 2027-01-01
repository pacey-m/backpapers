"""Ridge next-day forecast sign rule on NVIDIA and JPMorgan.

Paper: Mandal, S. (2026), "Does News Sentiment Add to Return Forecasts? A
Leakage-Controlled Walk-Forward Evaluation with Market-Aligned Labels",
arXiv:2611.40394. https://arxiv.org/abs/2611.40394

Rules (meta.json "rules"):
1. Trade NVDA and JPM independently, each with half of NAV (our choice: the
   paper reports each stock separately). SPY is never traded and always has
   weight 0. Each session's open, high, low, close and volume come from the
   regular-hours bars up to the decision time, for past sessions and today alike
   (our choice).
2. For each stock and session t, build ten features from data up to t: the price
   returns over 1, 2, 3 and 5 sessions (close_t / close_(t-k) - 1); the sample
   standard deviation of daily returns over the last 5 and the last 20 sessions;
   the intraday range (high - low) / close; the open-to-close return
   close / open - 1; the log volume change ln(volume_t / volume_(t-1)); and
   SPY's 1-session return. The exact formulas for range, volatility and volume
   change are our choice. The target of row t is the stock's return from the
   close of t to the close of t+1.
3. Forecast with a separate ridge regression for each stock. Standardise each
   feature with the mean and standard deviation of the training rows only, and
   leave the intercept unpenalised. Choose the penalty alpha (sum of squared
   errors + alpha times the sum of squared coefficients) by 5-split expanding
   time-series cross-validation inside the training rows, taking the lowest mean
   validation squared error. The grid is 13 values equally spaced in logs from
   0.001 to 1000. The scaler is refitted on each split's training part. The grid,
   number of splits and selection score are our choice.
4. Refit at the start of each calendar half-year (first session of January and
   of July) on an expanding window ending at the last session before it, and keep
   the scaler, penalty and coefficients fixed until the next refit (our choice to
   continue the paper's two half-year folds over all years). The window starts on
   2016-12-01. For JPM, fits from July 2019 onward start on 2018-09-17, as in the
   paper; earlier JPM fits start on 2016-12-01 (our choice). If the available
   history is shorter than the window, use all of it.
5. Within each window, the training rows run from the window's 21st session, the
   first with a full 20-session volatility, to its fourth-from-last session. The
   last three sessions of the window are purged, which keeps all targets inside
   the window.
6. If the forecast is above zero, hold the stock long at +0.5 of NAV. If it is
   below zero, hold it short at -0.5. If it is exactly zero, hold nothing in that
   stock (our choice).
7. Decide every session one minute before the close, so that the order fills at
   the close and the position earns the following day's return (our choice of
   execution time). Change a position only when the forecast sign changes.

Implementation notes
* 1-minute bars are needed so that today's figures run up to one minute before
  the close. Past sessions are cut at the same point by dropping their last bar
  (the one ending at the close, also on early-close days).
* lookback = 190,000 one-minute bars (about 488 sessions), deliberately far above
  the usual intraday guidance, because the model trains on daily rows. Once the
  expanding window is longer than this, it becomes a rolling one. The oldest
  session in the bar window may be cut off part-way, so it is dropped.
* No state is kept: each decision refits from the same window end date. The
  coefficients therefore stay fixed within a half-year, except that when the bar
  window no longer reaches the window start, the oldest training rows drop out
  as the half-year goes on.
* If the window start is not visible, every row with complete features is used
  (the first 20 available sessions lack a full 20-session volatility).
* Cross-validation uses contiguous, equal-sized validation blocks (as in
  scikit-learn's TimeSeriesSplit); a tie takes the larger alpha. Ridge is solved
  in closed form on standardised features and a centred target. A feature with
  no variation in the training rows is set to 0.
* With fewer than 60 training rows, or an unusable forecast, the stock is flat.
* "Change only when the sign changes": a position whose sign matches the forecast
  is kept untouched (None), so it drifts and is not rebalanced to 0.5.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = ["NVDA", "JPM"]
MARKET = "SPY"
SLICE = 0.5

RETURN_HORIZONS = (1, 2, 3, 5)
VOL_WINDOWS = (5, 20)
SKIP_SESSIONS = 20   # training starts at the window's 21st session
PURGE_SESSIONS = 3
MIN_TRAIN_ROWS = 60
N_SPLITS = 5
ALPHAS = np.logspace(-3.0, 3.0, 13)

WINDOW_START = pd.Timestamp("2016-12-01")
JPM_LATE_START = pd.Timestamp("2018-09-17")
JPM_LATE_FROM = pd.Timestamp("2019-07-01")


def _daily_bars(prices: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """One OHLCV row per session, every session cut one minute before its close."""
    day = prices.index.normalize()
    if day.tz is not None:
        day = day.tz_localize(None)
    # The last bar of each past session ends at its close; today's bars all stay.
    closing_bar = np.append(day[1:] != day[:-1], False)
    keep = ~closing_bar
    days = day[keep]

    def grouped(field: str):
        return prices[field].loc[keep].groupby(days)

    daily = {
        "open": grouped("open").first(),
        "high": grouped("high").max(),
        "low": grouped("low").min(),
        "close": grouped("close").last(),
        "volume": grouped("volume").sum(),
    }
    # The oldest session may be truncated by the lookback.
    return {field: table.iloc[1:] for field, table in daily.items()}


def _features(daily: dict[str, pd.DataFrame], ticker: str) -> pd.DataFrame:
    """The ten features of rule 2, one row per session."""
    close = daily["close"][ticker]
    volume = daily["volume"][ticker]
    market = daily["close"][MARKET]
    returns = close / close.shift(1) - 1.0

    columns = {f"ret{k}": close / close.shift(k) - 1.0 for k in RETURN_HORIZONS}
    for window in VOL_WINDOWS:
        columns[f"vol{window}"] = returns.rolling(window).std()
    columns["range"] = (daily["high"][ticker] - daily["low"][ticker]) / close
    columns["open_close"] = close / daily["open"][ticker] - 1.0
    columns["volume_change"] = np.log(volume / volume.shift(1))
    columns["market_ret"] = market / market.shift(1) - 1.0
    return pd.DataFrame(columns)


def _ridge_predict(
    x_train: np.ndarray, y_train: np.ndarray, x_new: np.ndarray, alpha: float
) -> np.ndarray:
    """Fit ridge on the training rows (scaler included) and predict ``x_new``."""
    mean = x_train.mean(axis=0)
    usable = np.ptp(x_train, axis=0) > 0.0
    scale = np.where(usable, x_train.std(axis=0), 1.0)
    z_train = np.where(usable, (x_train - mean) / scale, 0.0)
    z_new = np.where(usable, (x_new - mean) / scale, 0.0)

    intercept = y_train.mean()
    gram = z_train.T @ z_train + alpha * np.eye(x_train.shape[1])
    beta = np.linalg.solve(gram, z_train.T @ (y_train - intercept))
    return intercept + z_new @ beta


def _choose_alpha(x: np.ndarray, y: np.ndarray) -> float:
    """5-split expanding time-series cross-validation; ties take the larger alpha."""
    block = len(y) // (N_SPLITS + 1)
    best_alpha = float(ALPHAS[-1])
    best_error = np.inf
    for alpha in ALPHAS[::-1]:
        errors = []
        for split in range(N_SPLITS):
            cut = len(y) - (N_SPLITS - split) * block
            predicted = _ridge_predict(x[:cut], y[:cut], x[cut:cut + block], float(alpha))
            errors.append(np.mean((y[cut:cut + block] - predicted) ** 2))
        error = float(np.mean(errors))
        if error < best_error:
            best_alpha, best_error = float(alpha), error
    return best_alpha


def _forecast(daily: dict[str, pd.DataFrame], ticker: str, date: pd.Timestamp) -> float:
    """Next-session return forecast for ``ticker`` (NaN if it cannot be made)."""
    close = daily["close"][ticker]
    if len(close) == 0:
        return np.nan

    # The fit in force: the window ends before 1 January or 1 July.
    boundary = pd.Timestamp(year=date.year, month=1 if date.month <= 6 else 7, day=1)
    start = WINDOW_START
    if ticker == "JPM" and boundary >= JPM_LATE_FROM:
        start = JPM_LATE_START

    features = _features(daily, ticker)
    target = close.shift(-1) / close - 1.0
    in_window = (close.index >= start) & (close.index < boundary)

    x = features.loc[in_window].iloc[SKIP_SESSIONS:-PURGE_SESSIONS].to_numpy(dtype=float)
    y = target.loc[in_window].iloc[SKIP_SESSIONS:-PURGE_SESSIONS].to_numpy(dtype=float)
    complete = np.isfinite(x).all(axis=1) & np.isfinite(y)
    x, y = x[complete], y[complete]

    today = features.iloc[-1:].to_numpy(dtype=float)
    if len(y) < MIN_TRAIN_ROWS or not np.isfinite(today).all():
        return np.nan

    alpha = _choose_alpha(x, y)
    return float(_ridge_predict(x, y, today, alpha)[0])


class Strategy(BaseStrategy):
    universe = ["NVDA", "JPM", "SPY"]
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "1Min"
    fields = ["open", "high", "low", "close", "volume"]
    lookback = 190_000

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        daily = _daily_bars(prices)

        targets: dict[str, float | None] = {}
        for ticker in TRADED:
            forecast = _forecast(daily, ticker, ctx.date)
            wanted = float(np.sign(forecast)) if np.isfinite(forecast) else 0.0
            held = float(np.sign(ctx.holdings.get(ticker, 0.0)))
            targets[ticker] = None if wanted == held else wanted * SLICE

        if all(weight is None for weight in targets.values()):
            return None
        targets[MARKET] = 0.0
        return targets
