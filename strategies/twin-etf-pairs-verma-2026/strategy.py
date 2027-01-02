"""Close-substitute ETF pairs trading.

Paper: Verma, A. K. and Barkam, S. (2026), "The Cost of Waiting When Mean Reversion
Fails to Pay What Investors Capture after Execution and Costs". arXiv:2612.49486

Rules (meta.json "rules"):
1. Trade these 18 pairs, written as first fund / second fund. Group A: SPY/IVV,
   MDY/IJH, GLD/IAU, XLF/IYF, XLE/IYE, XLB/IYM, XLV/IYH, XLK/IYW, XLY/IYC.
   Group B: JNK/HYG, SLV/SIVR, USO/DBO, UUP/USDU, VNQ/IYR, SMH/SOXX, ICLN/PBW,
   CIBR/HACK, BOTZ/ROBO. Each pair is two funds of different sponsors for the same
   segment (the choice of most tickers and of which fund is first is ours).
2. Give each pair an equal slot of 1/18 of NAV. A slot with no open position stays
   in cash, and the capital of idle slots is not moved to other pairs. Gross
   exposure is therefore at most 1.
3. Interest adjustment, group B only: build a Treasury-bill account B from ^IRX,
   with B_t = B_(t-1) * (1 + r_(t-1)/100 * n/360), where r_(t-1) is the ^IRX close
   of the previous session in percent and n is the number of calendar days between
   the two sessions. Divide both funds' adjusted closes by B_t, and use these
   adjusted prices for the hedge slope, the gap and the score of group B pairs.
   Group A pairs use the adjusted closes unchanged.
4. For each pair, the hedge slope h is the OLS slope (with intercept) of the second
   fund's daily simple returns on the first fund's daily simple returns over the two
   calendar years before the current year, using the prices defined above. It is
   re-estimated each January and stays fixed through the year for new signals. A
   pair with fewer than 250 return observations in that window is not traded that
   year.
5. At each daily close, compute the hedged gap
   g_t = (h * ln P_first,t - ln P_second,t) / (1 + h) and the score
   z_t = (g_t - mean) / std, where mean and std are taken over the gap on the
   previous 60 trading days (t-60 to t-1, current day excluded, sample standard
   deviation), all computed with the same h.
6. Entry, for a pair with no open position: if z_t > 2, short the first fund with
   h/(1+h) of the slot and buy the second fund with 1/(1+h) of the slot; if
   z_t < -2, buy the first fund with h/(1+h) of the slot and short the second fund
   with 1/(1+h) of the slot. The trade executes at the next session's close.
7. Exit: for an open position, compute the score each day with the hedge h of its
   signal day and the current 60-day moving average and standard deviation. Close
   the position when the gap meets its average: z_t <= 0 for a position opened on
   z > 2, or z_t >= 0 for one opened on z < -2. The close executes at the next
   session's close.
8. An open position keeps the hedge and weights of its signal day, also across the
   turn of the year. There is at most one position per pair, and a new signal in
   that pair is only taken from the day after its exit signal. There is no
   stop-loss, no time limit, no year-end close, and no stress or volatility sizing.

Implementation notes
* No state is kept between calls. Each call replays every pair's entries and exits
  from the start of the history (expanding = True).
* The engine's expanding history starts on the first session on which every
  instrument is priced, which is BOTZ's listing in September 2016. So no pair has
  250 returns for a 2017 hedge (nothing opens in 2017, and no position is carried
  into 2018), and the 2018 hedges rest on returns from September 2016 to December
  2017 only. From 2019 on the hedge window is the full two calendar years.
* Each pair uses the days on which both of its funds have prices. A pair with no
  price today is left as it is.
* A hedge slope that is not positive is not a usable hedge, and the pair is not
  traded that year (not expected for close substitutes).
* ^IRX is forward-filled and is only a signal; it is never traded.
* None ("no change") is returned while the holdings already match the open pairs.
  When any pair opens or closes, the full target is sent, which also resets the
  other open pairs to their signal-day weights.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# (first fund, second fund)
GROUP_A = [
    ("SPY", "IVV"), ("MDY", "IJH"), ("GLD", "IAU"), ("XLF", "IYF"), ("XLE", "IYE"),
    ("XLB", "IYM"), ("XLV", "IYH"), ("XLK", "IYW"), ("XLY", "IYC"),
]
GROUP_B = [
    ("JNK", "HYG"), ("SLV", "SIVR"), ("USO", "DBO"), ("UUP", "USDU"), ("VNQ", "IYR"),
    ("SMH", "SOXX"), ("ICLN", "PBW"), ("CIBR", "HACK"), ("BOTZ", "ROBO"),
]
PAIRS = GROUP_A + GROUP_B
BILL = "^IRX"

SLOT = 1.0 / 18.0
WINDOW = 60
ENTRY_Z = 2.0
HEDGE_YEARS = 2
MIN_RETURNS = 250
EXIT_CHUNK = 64  # rows scored at a time while looking for an exit


def bill_account(prices: pd.DataFrame) -> np.ndarray:
    """Treasury-bill account built from the previous session's ^IRX yield."""
    rate = prices[BILL].ffill().fillna(0.0).to_numpy(dtype=float)
    days = np.diff(prices.index.to_numpy()) / np.timedelta64(1, "D")
    growth = 1.0 + rate[:-1] / 100.0 * days / 360.0
    return np.concatenate(([1.0], np.cumprod(growth)))


def yearly_hedges(first: np.ndarray, second: np.ndarray, years: np.ndarray) -> list[tuple[int, float]]:
    """(year, h) for each year with enough returns in the two calendar years before it."""
    x = first[1:] / first[:-1] - 1.0
    y = second[1:] / second[:-1] - 1.0
    return_years = years[1:]
    hedges = []
    for year in np.unique(years):
        window = (return_years >= year - HEDGE_YEARS) & (return_years < year)
        if int(window.sum()) < MIN_RETURNS:
            continue
        dx = x[window] - x[window].mean()
        dy = y[window] - y[window].mean()
        variance = float(dx @ dx)
        if variance <= 0.0:
            continue
        h = float(dx @ dy) / variance
        if h > 0.0:
            hedges.append((int(year), h))
    return hedges


def scores(log_first: np.ndarray, log_second: np.ndarray, h: float, start: int, stop: int) -> np.ndarray:
    """z of rows start..stop-1, each against the WINDOW gaps before it (start >= WINDOW)."""
    gap = (h * log_first[start - WINDOW:stop] - log_second[start - WINDOW:stop]) / (1.0 + h)
    past = np.lib.stride_tricks.sliding_window_view(gap[:-1], WINDOW)
    mean = past.mean(axis=1)
    std = past.std(axis=1, ddof=1)
    return np.divide(gap[WINDOW:] - mean, std, out=np.full(len(mean), np.nan), where=std > 0.0)


def exit_row(log_first: np.ndarray, log_second: np.ndarray, h: float, side: int, entry: int) -> int | None:
    """First row after ``entry`` on which the gap meets its average, or None."""
    rows = len(log_first)
    for start in range(entry + 1, rows, EXIT_CHUNK):
        z = scores(log_first, log_second, h, start, min(start + EXIT_CHUNK, rows))
        # side = -1 (opened on z > 2) exits on z <= 0; side = +1 exits on z >= 0.
        hits = np.flatnonzero(side * z >= 0.0)
        if hits.size:
            return start + int(hits[0])
    return None


def open_position(first: np.ndarray, second: np.ndarray, years: np.ndarray) -> tuple[int, float]:
    """Replay the pair: (side of the first fund, h) open after the last row; side 0 = flat."""
    log_first = np.log(first)
    log_second = np.log(second)
    free = WINDOW  # first row on which a new signal may be taken
    for year, h in yearly_hedges(first, second, years):
        start = max(int(np.searchsorted(years, year, side="left")), free)
        stop = int(np.searchsorted(years, year, side="right"))
        if start >= stop:
            continue
        z = scores(log_first, log_second, h, start, stop)
        for k in np.flatnonzero(np.abs(z) > ENTRY_Z):
            row = start + int(k)
            if row < free:
                continue
            side = -1 if z[k] > 0.0 else 1
            closed = exit_row(log_first, log_second, h, side, row)
            if closed is None:
                return side, h
            free = closed + 1
    return 0, 0.0


class Strategy(BaseStrategy):
    universe = [
        "SPY", "IVV", "MDY", "IJH", "GLD", "IAU", "XLF", "IYF", "XLE", "IYE",
        "XLB", "IYM", "XLV", "IYH", "XLK", "IYW", "XLY", "IYC", "JNK", "HYG",
        "SLV", "SIVR", "USO", "DBO", "UUP", "USDU", "VNQ", "IYR", "SMH", "SOXX",
        "ICLN", "PBW", "CIBR", "HACK", "BOTZ", "ROBO", "^IRX",
    ]
    rebalance = "D"
    lookback = 260
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        years = prices.index.year.to_numpy()
        bill = bill_account(prices)
        target: dict[str, float | None] = {}
        changed = False

        for pair in PAIRS:
            first_name, second_name = pair
            first = prices[first_name].to_numpy(dtype=float)
            second = prices[second_name].to_numpy(dtype=float)
            valid = (first > 0.0) & (second > 0.0)
            if not valid[-1]:
                target[first_name] = None
                target[second_name] = None
                continue

            divisor = bill[valid] if pair in GROUP_B else 1.0
            side, h = open_position(first[valid] / divisor, second[valid] / divisor, years[valid])

            if side == 0:
                target[first_name] = 0.0
                target[second_name] = 0.0
            else:
                target[first_name] = float(side * SLOT * h / (1.0 + h))
                target[second_name] = float(-side * SLOT / (1.0 + h))

            # A pair has opened or closed if the holdings' direction differs from the target's.
            for name in pair:
                if np.sign(ctx.holdings.get(name, 0.0)) != np.sign(target[name]):
                    changed = True

        return target if changed else None
