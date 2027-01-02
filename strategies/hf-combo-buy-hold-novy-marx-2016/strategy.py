"""High-frequency combo: industry momentum plus industry-relative reversal, 10%/50% buy/hold spread.

Paper: Novy-Marx, R. and Velikov, M. (2016), "A Taxonomy of Anomalies and Their
Trading Costs", Review of Financial Studies 29(1), 104-147. doi:10.1093/rfs/hhv063

Rules (meta.json "rules"):
1. On the last session of each month, take the current S&P 500 members that have
   an adjusted close on that day and on the last session of the previous month, a
   market value and a SIC code. Financial firms are included.
2. Compute each stock's past-month return as this month-end close divided by the
   previous month-end close, minus 1. Assign each stock to one of the Fama-French
   49 industries from its SIC code. An industry's past-month return is the
   value-weighted average of its eligible members' returns, including the stock
   itself, weighted by market value at the start of the month (current market
   value divided by one plus the stock's past-month return; our choice).
3. For each stock compute its industry-relative return: its past-month return
   minus its industry's past-month return.
4. Rank all eligible stocks in ascending order on their industry's past-month
   return (high rank = winning industry). Separately rank them in descending order
   on the industry-relative return (high rank = lagged its industry most). The
   combo score is the sum of the two ranks. Tied values get the average rank (our
   choice).
5. Convert the combo score into a percentile among all eligible stocks. Open a
   long position in a stock not already held long when its score is in the top
   10%. Open a short position in a stock not already held short when its score is
   in the bottom 10%. Breakpoints come from the eligible S&P 500 members.
6. Keep an existing long while the stock's score stays in the top 50%, and sell it
   once it leaves the top 50%. Keep an existing short while the score stays in the
   bottom 50%, and cover it once it leaves the bottom 50%. A stock that stops being
   eligible is closed. On the first decision date only the top and bottom 10% are
   held.
7. Value-weight each side by current market value. Long weights sum to +1.0 and
   short weights sum to -1.0, including both new and retained names, and all
   weights are reset to these values each month.

Implementation notes
* The previous month-end is the last row of the window that falls in an earlier
  calendar month than the decision date. The engine's forced first decision is not
  a month-end; there the decision date's close stands in for "this month-end".
* The percentile p is the ascending average-tie rank of the combo score divided by
  the number of eligible stocks. Long entry: p > 0.90, long kept: p > 0.50.
  Short entry: p <= 0.10, short kept: p <= 0.50.
* Existing positions are read from the sign of ctx.holdings. A position that flips
  must pass the entry rule of the other side.
* Industry-relative returns are rounded to 12 decimals, so that floating-point
  noise does not break ties (for example between stocks alone in their industry).
* If one side is empty it is left at zero. Each side is scaled by 1 - 1e-12 so
  that rounding cannot push gross exposure above 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_ENTRY = 0.90
SHORT_ENTRY = 0.10
HOLD_BREAKPOINT = 0.50
LEG_GROSS = 1.0 - 1e-12
OTHER_INDUSTRY = 49

# Fama-French 49 industries: {number: inclusive SIC ranges}. Unmatched codes are "Other" (49).
FF49: dict[int, tuple[tuple[int, int], ...]] = {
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
    31: ((4900, 4949),),  # Util
    32: ((4800, 4899),),  # Telcm
    33: ((7020, 7021), (7030, 7033), (7200, 7212), (7214, 7217), (7219, 7299), (7395, 7395),
         (7500, 7500), (7510, 7515), (7520, 7549), (7600, 7699), (8100, 8499), (8600, 8699),
         (8800, 8899)),  # PerSv
    34: ((2750, 2759), (3993, 3993), (4220, 4229), (7218, 7218), (7300, 7369), (7374, 7374),
         (7376, 7385), (7389, 7394), (7396, 7397), (7399, 7399), (7519, 7519), (8700, 8748),
         (8900, 8999)),  # BusSv
    35: ((3570, 3579), (3680, 3689), (3695, 3695)),  # Hardw
    36: ((7370, 7373), (7375, 7375)),  # Softw
    37: ((3622, 3622), (3661, 3666), (3669, 3679), (3810, 3810), (3812, 3812)),  # Chips
    38: ((3811, 3811), (3820, 3827), (3829, 3839)),  # LabEq
    39: ((2520, 2549), (2600, 2639), (2670, 2699), (2760, 2761), (3950, 3955)),  # Paper
    40: ((2440, 2449), (2640, 2659), (3220, 3221), (3410, 3412)),  # Boxes
    41: ((4000, 4013), (4040, 4049), (4100, 4100), (4110, 4121), (4130, 4131), (4140, 4151),
         (4170, 4173), (4190, 4200), (4210, 4219), (4230, 4231), (4240, 4249), (4400, 4799)),  # Trans
    42: ((5000, 5199),),  # Whlsl
    43: ((5200, 5736), (5750, 5799), (5900, 5999)),  # Rtail
    44: ((5800, 5829), (5890, 5899), (7000, 7019), (7040, 7049), (7213, 7213)),  # Meals
    45: ((6000, 6199),),  # Banks
    46: ((6300, 6411),),  # Insur
    47: ((6500, 6553),),  # RlEst
    48: ((6200, 6299), (6700, 6799)),  # Fin
    49: ((4950, 4961), (4970, 4971), (4990, 4991)),  # Other
}


def ff49_industry(sic: pd.Series) -> pd.Series:
    """Fama-French 49 industry number of each SIC code."""
    codes = sic.to_numpy(dtype=float)
    industry = np.full(len(codes), OTHER_INDUSTRY)
    for number, ranges in FF49.items():
        for low, high in ranges:
            industry[(codes >= low) & (codes <= high)] = number
    return pd.Series(industry, index=sic.index)


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        accounts = ctx.accounts
        earlier = np.flatnonzero(prices.index.to_period("M") < ctx.date.to_period("M"))
        if accounts is None or len(earlier) == 0:
            return {}

        # Eligible members: both closes, a market value and a SIC code.
        data = pd.DataFrame({
            "close": prices.iloc[-1],
            "previous": prices.iloc[earlier[-1]],
            "cap": accounts.market_cap.reindex(prices.columns),
            "sic": pd.to_numeric(accounts.industry.reindex(prices.columns), errors="coerce"),
        }).astype(float)
        data = data.replace([np.inf, -np.inf], np.nan).dropna()
        data = data[(data["close"] > 0.0) & (data["previous"] > 0.0) & (data["cap"] > 0.0)]
        if data.empty:
            return {}

        # Past-month return and value-weighted industry return (start-of-month weights).
        ret = data["close"] / data["previous"] - 1.0
        start_cap = data["cap"] / (1.0 + ret)
        industry = ff49_industry(data["sic"])
        industry_ret = ((start_cap * ret).groupby(industry).transform("sum")
                        / start_cap.groupby(industry).transform("sum"))
        relative = (ret - industry_ret).round(12)

        # Combo score and its percentile.
        combo = (industry_ret.rank(method="average", ascending=True)
                 + relative.rank(method="average", ascending=False))
        pct = combo.rank(method="average") / len(combo)

        # Buy/hold spread: enter in the extreme 10%, keep while in the extreme half.
        held = pd.Series([ctx.holdings.get(t, 0.0) for t in pct.index], index=pct.index, dtype=float)
        longs = (pct > LONG_ENTRY) | ((held > 0.0) & (pct > HOLD_BREAKPOINT))
        shorts = (pct <= SHORT_ENTRY) | ((held < 0.0) & (pct <= HOLD_BREAKPOINT))

        target: dict[str, float] = {}
        for side, members in ((1.0, longs), (-1.0, shorts)):
            cap = data.loc[members, "cap"]
            if cap.empty:
                continue
            leg = side * LEG_GROSS * cap / cap.sum()
            target.update({t: float(w) for t, w in leg.items()})
        return target
