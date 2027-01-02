"""Monthly reversal on the last five days' returns, industry-adjusted.

Paper: Krecetovs, A. (2016), "Essays on empirical asset pricing", PhD thesis,
Imperial College London. doi:10.25560/44527

Rules (meta.json "rules"):
1. On the last session of each month, start from the S&P 500 members on that
   date. A stock is eligible only if it has a daily close on the last session of
   the previous month and on every session of the month just ended, and a
   positive market value. No minimum price or size filter is applied.
2. For each eligible stock, compute la5: the simple average of its daily
   close-to-close returns on the last five sessions of the month just ended.
3. Assign each stock to one of the 49 Fama-French industries by its SIC code
   (missing or unmatched codes go to 'Other'). Subtract from each stock's la5
   the equal-weighted average la5 of the eligible stocks in its industry.
4. Rank the eligible stocks on the industry-adjusted la5 and split them into ten
   groups of nearly equal size, using all eligible members for the breakpoints.
   Within a group, weight stocks in proportion to their market value on the
   decision date.
5. Go long the group with the lowest adjusted la5 (weights sum to +100% of NAV)
   and short the group with the highest (weights sum to -100% of NAV). All other
   stocks have zero weight.
6. Hold the positions for one month and rebuild both groups at the next
   month-end.

Implementation notes
* Decisions are made only at month-ends. The engine's forced first decision (not
  a month-end) returns None, so the first portfolio is formed at the first
  month-end.
* Missing prices are not forward-filled: a stock with any gap is dropped for
  that month.
* Market value is ctx.accounts.market_cap (the whole company for each of its
  share classes). No accounting items are used.
* The industry ranges follow Siccodes49 from Kenneth French's data library.
  Industry 49 (Other) takes every code not listed for industries 1-48.
* A stock alone in its industry has an adjusted signal of 0 and stays eligible.
* Ties are broken by ticker. The groups come from numpy.array_split, so any
  extra stocks go to the first groups.
* With fewer than 100 eligible stocks, all weights are zero.
* Each leg is scaled by a factor a hair below 1 so that rounding cannot push
  gross exposure above 2.0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_DAYS = 5
GROUPS = 10
MIN_STOCKS = 100
LEG = 1.0 - 1e-9
OTHER = 49

# Fama-French 49 industries 1-48: inclusive SIC code ranges.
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
    19: ((3300, 3300), (3310, 3317), (3320, 3325), (3330, 3341), (3350, 3357), (3360, 3399)),  # Steel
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
         (7349, 7353), (7359, 7369), (7374, 7374), (7376, 7385), (7389, 7394), (7396, 7397),
         (7399, 7399), (7519, 7519), (8700, 8700), (8710, 8713), (8720, 8721), (8730, 8734),
         (8740, 8748), (8900, 8911), (8920, 8999)),  # BusSv
    35: ((3570, 3579), (3680, 3689), (3695, 3695)),  # Hardw
    36: ((7370, 7373), (7375, 7375)),  # Softw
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


def _industry(sic: np.ndarray) -> np.ndarray:
    """Fama-French 49 industry of each SIC code; missing or unmatched codes are 'Other'."""
    industry = np.full(len(sic), OTHER)
    for number, ranges in FF49_RANGES.items():
        for low, high in ranges:
            industry[(sic >= low) & (sic <= high)] = number
    return industry


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if not ctx.is_month_end:
            return None

        months = prices.index.to_period("M")
        sessions = int((months == months[-1]).sum())
        if len(prices) <= sessions:
            return {}
        # The previous month's last close and every close of the month just ended.
        window = prices.iloc[-(sessions + 1):]

        cap = ctx.accounts.market_cap.reindex(prices.columns).astype(float)
        eligible = window.notna().all() & np.isfinite(cap) & (cap > 0.0)
        tickers = sorted(eligible.index[eligible.to_numpy()])
        if len(tickers) < MIN_STOCKS:
            return {}

        closes = window[tickers].iloc[-(SIGNAL_DAYS + 1):].to_numpy(dtype=float)
        la5 = pd.Series((closes[1:] / closes[:-1] - 1.0).mean(axis=0), index=tickers)

        sic = pd.to_numeric(ctx.accounts.industry.reindex(tickers), errors="coerce")
        industry = _industry(sic.to_numpy(dtype=float))
        adjusted = la5 - la5.groupby(industry).transform("mean")

        # Tickers are already sorted, so a stable sort breaks ties by name.
        order = np.argsort(adjusted.to_numpy(), kind="stable")
        groups = np.array_split(order, GROUPS)

        target: dict[str, float] = {}
        for group, sign in ((groups[0], LEG), (groups[-1], -LEG)):
            names = [tickers[i] for i in group]
            values = cap[names].to_numpy()
            for name, share in zip(names, values / values.sum()):
                target[name] = float(sign * share)
        return target
