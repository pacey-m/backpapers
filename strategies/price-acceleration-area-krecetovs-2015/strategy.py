"""Price acceleration long-short (area under the month's price path).

Paper: Krecetovs, A. (2015), "Essays on empirical asset pricing", PhD thesis,
Imperial College London (Spiral), Chapter 4. doi:10.25560/44527

Rules (meta.json "rules"):
1. At the last session of each month, take the S&P 500 members on that date. A
   stock is eligible only if it has a close on the last session of the previous
   month and on every session of the month just ended, and a market value on the
   decision date.
2. For each eligible stock, let P0 be the close on the last session of the
   previous month and P_t the close on session t of the month just ended
   (t = 1..N, with N the number of sessions in that month). Rebase the path to
   the starting price: p_t = P_t / P0 (the rebasing is our choice).
3. Compute acA = sum over t = 1..N-1 of [1 + (p_N - 1) * t / N - p_t], that is,
   the straight line from the start price to the end price minus the actual
   price, added over the days. A positive value means the path ran below the line
   (accelerating); a negative value means it ran above (decelerating).
4. Industry-adjust: assign each stock to one of the Fama-French 49 industries
   from its SIC code (missing or unmatched codes go to 'Other', our choice), and
   subtract from its acA the equal-weighted mean acA of the eligible stocks in
   the same industry (equal weighting of the mean is our choice).
5. Rank all eligible stocks on the industry-adjusted acA and split them into ten
   equal-count groups (breakpoints from all eligible members, our choice). Go
   long the group with the lowest values and short the group with the highest
   values.
6. Weight stocks within each group by market value on the decision date. The
   long side totals +100% of NAV and the short side -100% of NAV. All other
   stocks have zero weight.
7. Hold the positions for one month and rebuild both groups at the next
   month-end.

Implementation notes
* The formation month is the calendar month of the decision date; its sessions
  are all price rows in that month and P0 is the row just before them. (The
  engine's one forced initial decision, two sessions before OOS_START, is not a
  month-end; there the month to date is used.)
* The group size is floor(eligible / 10). Ties are broken by ticker.
* With fewer than 100 eligible stocks nothing is held.
* A stock alone in its industry has an adjusted value of 0.
* The market value is the engine's ``market_cap``: the whole company, also for
  each line of a company with several share classes.
* Each side is scaled to 1 - 1e-9 so that rounding cannot push gross exposure
  above 2.
* Industry ranges follow Kenneth French's Siccodes49 definition. Industry 49
  (Other) takes every code not listed below.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

GROUPS = 10
MIN_STOCKS = 100
SIDE = 1.0 - 1e-9
OTHER = 49

# Fama-French 49 industries: {number: ((first SIC, last SIC), ...)}
FF49_RANGES = {
    1: ((100, 299), (700, 799), (910, 919), (2048, 2048)),  # Agric
    2: ((2000, 2046), (2050, 2063), (2070, 2079), (2090, 2092), (2095, 2095), (2098, 2099)),  # Food
    3: ((2064, 2068), (2086, 2087), (2096, 2097)),  # Soda
    4: ((2080, 2080), (2082, 2085)),  # Beer
    5: ((2100, 2199),),  # Smoke
    6: ((920, 999), (3650, 3652), (3732, 3732), (3930, 3931), (3940, 3949)),  # Toys
    7: ((7800, 7833), (7840, 7841), (7900, 7900), (7910, 7911), (7920, 7933), (7940, 7949),
        (7980, 7980), (7990, 7999)),  # Fun
    8: ((2700, 2749), (2770, 2771), (2780, 2799)),  # Books
    9: ((2047, 2047), (2391, 2392), (2510, 2519), (2590, 2599), (2840, 2844), (3160, 3161),
        (3170, 3172), (3190, 3199), (3229, 3231), (3260, 3260), (3262, 3263), (3269, 3269),
        (3630, 3639), (3750, 3751), (3800, 3800), (3860, 3861), (3870, 3873), (3910, 3911),
        (3914, 3915), (3960, 3962), (3991, 3991), (3995, 3995)),  # Hshld
    10: ((2300, 2390), (3020, 3021), (3100, 3111), (3130, 3131), (3140, 3151), (3963, 3965)),  # Clths
    11: ((8000, 8099),),  # Hlth
    12: ((3693, 3693), (3840, 3851)),  # MedEq
    13: ((2830, 2831), (2833, 2836)),  # Drugs
    14: ((2800, 2829), (2850, 2879), (2890, 2899)),  # Chems
    15: ((3031, 3031), (3041, 3041), (3050, 3053), (3060, 3099)),  # Rubbr
    16: ((2200, 2284), (2290, 2295), (2297, 2299), (2393, 2395), (2397, 2399)),  # Txtls
    17: ((800, 899), (2400, 2439), (2450, 2459), (2490, 2499), (2660, 2661), (2950, 2952),
         (3200, 3200), (3210, 3211), (3240, 3241), (3250, 3259), (3261, 3261), (3264, 3264),
         (3270, 3275), (3280, 3281), (3290, 3293), (3295, 3299), (3420, 3433), (3440, 3442),
         (3446, 3446), (3448, 3452), (3490, 3499), (3996, 3996)),  # BldMt
    18: ((1500, 1511), (1520, 1549), (1600, 1799)),  # Cnstr
    19: ((3300, 3300), (3310, 3317), (3320, 3325), (3330, 3341), (3350, 3357), (3360, 3379),
         (3390, 3399)),  # Steel
    20: ((3400, 3400), (3443, 3444), (3460, 3479)),  # FabPr
    21: ((3510, 3536), (3538, 3538), (3540, 3569), (3580, 3582), (3585, 3586), (3589, 3599)),  # Mach
    22: ((3600, 3600), (3610, 3613), (3620, 3621), (3623, 3629), (3640, 3646), (3648, 3649),
         (3660, 3660), (3690, 3692), (3699, 3699)),  # ElcEq
    23: ((2296, 2296), (2396, 2396), (3010, 3011), (3537, 3537), (3647, 3647), (3694, 3694),
         (3700, 3700), (3710, 3711), (3713, 3716), (3790, 3792), (3799, 3799)),  # Autos
    24: ((3720, 3721), (3723, 3725), (3728, 3729)),  # Aero
    25: ((3730, 3731), (3740, 3743)),  # Ships
    26: ((3480, 3489), (3760, 3769), (3795, 3795)),  # Guns
    27: ((1040, 1049),),  # Gold
    28: ((1000, 1039), (1050, 1119), (1400, 1499)),  # Mines
    29: ((1200, 1299),),  # Coal
    30: ((1300, 1300), (1310, 1339), (1370, 1382), (1389, 1389), (2900, 2912), (2990, 2999)),  # Oil
    31: ((4900, 4900), (4910, 4911), (4920, 4925), (4930, 4932), (4939, 4942)),  # Util
    32: ((4800, 4800), (4810, 4813), (4820, 4822), (4830, 4841), (4880, 4892), (4899, 4899)),  # Telcm
    33: ((7020, 7021), (7030, 7033), (7200, 7200), (7210, 7212), (7214, 7217), (7219, 7221),
         (7230, 7231), (7240, 7241), (7250, 7251), (7260, 7299), (7395, 7395), (7500, 7500),
         (7510, 7515), (7520, 7549), (7600, 7600), (7620, 7620), (7622, 7623), (7629, 7631),
         (7640, 7641), (7690, 7699), (8100, 8499), (8600, 8699), (8800, 8899)),  # PerSv
    34: ((2750, 2759), (3993, 3993), (4220, 4229), (7218, 7218), (7300, 7300), (7310, 7342),
         (7349, 7353), (7359, 7369), (7376, 7385), (7389, 7394), (7396, 7397), (7399, 7399),
         (7519, 7519), (8700, 8700), (8710, 8713), (8720, 8721), (8730, 8734), (8740, 8748),
         (8900, 8911), (8920, 8999)),  # BusSv
    35: ((3570, 3579), (3680, 3689), (3695, 3695)),  # Hardw
    36: ((7370, 7375),),  # Softw
    37: ((3622, 3622), (3661, 3666), (3669, 3679), (3810, 3810), (3812, 3812)),  # Chips
    38: ((3811, 3811), (3820, 3827), (3829, 3839)),  # LabEq
    39: ((2520, 2549), (2600, 2639), (2670, 2699), (2760, 2761), (3950, 3955)),  # Paper
    40: ((2440, 2449), (2640, 2659), (3220, 3221), (3410, 3412)),  # Boxes
    41: ((4000, 4013), (4040, 4049), (4100, 4100), (4110, 4121), (4130, 4131), (4140, 4142),
         (4150, 4151), (4170, 4173), (4190, 4200), (4210, 4219), (4230, 4231), (4240, 4249),
         (4400, 4700), (4710, 4712), (4720, 4749), (4780, 4780), (4782, 4785), (4789, 4789)),  # Trans
    42: ((5000, 5000), (5010, 5015), (5020, 5023), (5030, 5060), (5063, 5065), (5070, 5078),
         (5080, 5088), (5090, 5094), (5099, 5100), (5110, 5113), (5120, 5122), (5130, 5172),
         (5180, 5182), (5190, 5199)),  # Whlsl
    43: ((5200, 5200), (5210, 5231), (5250, 5251), (5260, 5261), (5270, 5271), (5300, 5300),
         (5310, 5311), (5320, 5320), (5330, 5331), (5334, 5334), (5340, 5349), (5390, 5400),
         (5410, 5412), (5420, 5469), (5490, 5500), (5510, 5579), (5590, 5700), (5710, 5722),
         (5730, 5736), (5750, 5799), (5900, 5900), (5910, 5912), (5920, 5932), (5940, 5990),
         (5992, 5995), (5999, 5999)),  # Rtail
    44: ((5800, 5829), (5890, 5899), (7000, 7000), (7010, 7019), (7040, 7049), (7213, 7213)),  # Meals
    45: ((6000, 6000), (6010, 6036), (6040, 6062), (6080, 6082), (6090, 6100), (6110, 6113),
         (6120, 6179), (6190, 6199)),  # Banks
    46: ((6300, 6300), (6310, 6331), (6350, 6351), (6360, 6361), (6370, 6379), (6390, 6411)),  # Insur
    47: ((6500, 6500), (6510, 6510), (6512, 6515), (6517, 6532), (6540, 6541), (6550, 6553),
         (6590, 6599), (6610, 6611)),  # RlEst
    48: ((6200, 6299), (6700, 6700), (6710, 6726), (6730, 6733), (6740, 6779), (6790, 6795),
         (6798, 6799)),  # Fin
}


def _sic_table() -> np.ndarray:
    """Industry number for every four-digit SIC code."""
    table = np.full(10_000, OTHER)
    for industry, ranges in FF49_RANGES.items():
        for first, last in ranges:
            table[first:last + 1] = industry
    return table


SIC_TABLE = _sic_table()


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 30  # a month has at most 23 sessions, plus the previous month-end

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_month = prices.index.to_period("M") == ctx.date.to_period("M")
        start = int(np.argmax(in_month)) - 1  # last session of the previous month
        if start < 0:
            return {}
        path = prices.iloc[start:]

        cap = ctx.accounts.market_cap.reindex(path.columns).astype(float)
        eligible = (path > 0).all(axis=0) & np.isfinite(cap) & (cap > 0)
        names = path.columns[eligible.to_numpy()]
        if len(names) < MIN_STOCKS:
            return {}

        values = path[names].to_numpy(dtype=float)
        rebased = values / values[0]
        sessions = len(path) - 1
        steps = np.arange(1, sessions) / sessions  # t / N for t = 1..N-1
        line = 1.0 + np.outer(steps, rebased[-1] - 1.0)
        area = pd.Series((line - rebased[1:-1]).sum(axis=0), index=names)

        sic = pd.to_numeric(ctx.accounts.industry.reindex(names), errors="coerce").to_numpy(dtype=float)
        valid = np.isfinite(sic) & (sic >= 0) & (sic < len(SIC_TABLE))
        industry = SIC_TABLE[np.where(valid, sic, 0).astype(int)]
        adjusted = area - area.groupby(industry).transform("mean")

        ranked = adjusted.sort_index().sort_values(kind="stable")
        size = len(ranked) // GROUPS
        long_cap = cap[ranked.index[:size]]
        short_cap = cap[ranked.index[-size:]]

        target = {t: float(w) for t, w in (SIDE * long_cap / long_cap.sum()).items()}
        target.update({t: float(w) for t, w in (-SIDE * short_cap / short_cap.sum()).items()})
        return target
