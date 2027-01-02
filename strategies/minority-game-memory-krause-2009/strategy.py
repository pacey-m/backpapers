"""Minority-game predictions with adaptive memory length (weekly).

Paper: Krause, A. (2009), "Evaluating the performance of adapting trading
strategies with different memory lengths", arXiv:0901.0447.

Rules (meta.json "rules"):
1. On the last session of each week, take the S&P 500 members on that date. For
   each one, build its series of weekly closes (adjusted close on the last
   session of every week) from the start of the data up to and including the
   decision week.
2. Turn each stock's weekly closes into a binary series: 1 if the close is higher
   than the previous weekly close, 0 otherwise (an unchanged price counts as 0,
   our choice). The history of memory length M is the last M of these values.
3. For each memory length M from 1 to 10, a strategy is a table that gives a
   prediction (up or down) for each of the 2^M possible histories. For
   M = 1, 2, 3 use all possible tables (4, 16, 256). For M = 4 to 10 use 10,000
   different tables drawn at random once with a fixed seed (our choice) and
   shared by all stocks and dates.
4. Score every strategy, separately for each stock, as the number of past weeks
   in which its prediction from the preceding M values matched the realised
   direction. Use all history so far with no discounting, including the week just
   ended. All memory lengths are scored on the same weeks, starting with the
   stock's 11th weekly direction (our choice).
5. For each M take the highest-scoring strategy, then take the memory length
   whose best strategy has the highest score. Apply that strategy to the latest M
   directions to predict next week. Ties go to the shortest memory length, and
   within a memory length to the first table in the list, with tables ordered so
   that 'down' comes before 'up' (our choice).
6. A stock is eligible only once it has at least 100 weekly directions (about the
   500 trading days of learning that the paper leaves out of its evaluation).
   Expand the window from there with all the history available.
7. If the prediction is up, hold the stock long. If it is down, hold no position
   in it. There are no short positions.
8. Weight the stocks equally: with N eligible members on the decision date, each
   predicted-up stock gets 1/N of NAV and each predicted-down stock's 1/N stays
   in cash. Keep the targets until the next weekly decision.

Implementation notes
* Weekly closes are the rows of the last session of each calendar week. A stock
  with no price on that session has that weekly close dropped, and directions are
  taken between consecutive available weekly closes.
* Only complete weeks are used: on the engine's forced first decision (not a week
  end) the current partial week is left out.
* The random tables come from a seeded splitmix64 generator (deterministic
  integer arithmetic), built once when the module is loaded. A history is coded
  as an integer with the latest week in the lowest bit. A table is read as a
  binary number whose most significant bit is the prediction for history 0, and
  each set is sorted ascending, with down = 0 and up = 1.
* With diff[p] = (scored weeks with history p followed by up) - (followed by
  down), a table s scores (number of scored down weeks) + s . diff. The first
  term is the same for every table and memory length, so s . diff is compared.
  For M <= 3 (all tables) the best score is the sum of the positive diff entries,
  and the first best table predicts up only where diff > 0.
* All values in the scores are small integers, so float32 arithmetic is exact and
  ties are exact.
* No state is kept between calls: scores are recomputed from the whole history.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_MEMORY = 10
MEMORIES = range(1, MAX_MEMORY + 1)
ALL_TABLES_UP_TO = 3
N_TABLES = 10_000
N_DRAWS = 11_000          # spare draws, so that 10,000 different tables remain
SEED = 0
FIRST_SCORED = MAX_MEMORY  # 0-based index of the 11th weekly direction
MIN_DIRECTIONS = 100


def _splitmix64(x: np.ndarray) -> np.ndarray:
    """Seeded pseudo-random 64-bit words from a uint64 counter array."""
    z = x + np.uint64(0x9E3779B97F4A7C15)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return z ^ (z >> np.uint64(31))


def _random_tables(memory: int) -> np.ndarray:
    """N_TABLES different 0/1 tables of length 2^memory, sorted as binary numbers."""
    size = 2 ** memory
    offset = np.uint64((SEED << 48) + (memory << 32))
    if size == 16:
        # Draw without replacement from all 65,536 tables.
        keys = _splitmix64(offset + np.arange(2 ** size, dtype=np.uint64))
        chosen = np.sort(np.argsort(keys, kind="stable")[:N_TABLES])
        packed = chosen.astype(">u2").view(np.uint8).reshape(N_TABLES, 2)
    else:
        words_per_table = (size + 63) // 64
        words = _splitmix64(offset + np.arange(N_DRAWS * words_per_table, dtype=np.uint64))
        raw = words.astype(">u8").view(np.uint8).reshape(N_DRAWS, words_per_table * 8)[:, : size // 8]
        _, first = np.unique(raw, axis=0, return_index=True)
        packed = np.unique(raw[np.sort(first)[:N_TABLES]], axis=0)  # sorted rows
    return np.unpackbits(packed, axis=1).astype(np.float32)


TABLES = {m: _random_tables(m) for m in MEMORIES if m > ALL_TABLES_UP_TO}


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 490        # about 101 weeks: 100 weekly directions
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weeks = prices.index.to_period("W")
        week_last = np.append(np.asarray(weeks[:-1] != weeks[1:]), ctx.is_week_end)
        closes = prices.to_numpy(dtype=float)[week_last]

        names: list[str] = []
        diffs: dict[int, list[np.ndarray]] = {m: [] for m in MEMORIES}
        latest: dict[int, list[int]] = {m: [] for m in MEMORIES}
        for column, name in enumerate(prices.columns):
            series = closes[:, column]
            series = series[np.isfinite(series)]
            if len(series) - 1 < MIN_DIRECTIONS:
                continue
            up = (series[1:] > series[:-1]).astype(np.int64)
            n = len(up)
            sign = 2.0 * up[FIRST_SCORED:] - 1.0
            history = np.zeros(n - FIRST_SCORED, dtype=np.int64)
            now = 0
            for m in MEMORIES:
                history += up[FIRST_SCORED - m: n - m] << (m - 1)
                now += int(up[n - m]) << (m - 1)
                diffs[m].append(np.bincount(history, weights=sign, minlength=2 ** m))
                latest[m].append(now)
            names.append(name)

        count = len(names)
        if count == 0:
            return {}

        rows = np.arange(count)
        best = np.full(count, -np.inf)
        predict_up = np.zeros(count, dtype=bool)
        for m in MEMORIES:
            diff = np.array(diffs[m], dtype=np.float32)   # (stocks, histories)
            now_code = np.array(latest[m])
            if m <= ALL_TABLES_UP_TO:
                score = np.maximum(diff, 0.0).sum(axis=1)
                says_up = diff[rows, now_code] > 0.0
            else:
                table = TABLES[m]
                scores = diff @ table.T                   # (stocks, tables)
                pick = scores.argmax(axis=1)              # first best table
                score = scores[rows, pick]
                says_up = table[pick, now_code] > 0.0
            better = score > best                         # ties keep the shorter memory
            best = np.where(better, score, best)
            predict_up = np.where(better, says_up, predict_up)

        share = 1.0 / count
        return {name: share for name, is_up in zip(names, predict_up) if is_up}
