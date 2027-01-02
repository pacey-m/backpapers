"""Industry same-calendar-month seasonality (long-short).

Paper: Keloharju, M., Linnainmaa, J. T. and Nyberg, P. M. (2016), "Return
Seasonalities", The Journal of Finance 71(4), 1557-1590. doi:10.1111/jofi.12398

Rules (meta.json "rules"):
1. Universe: on each decision date take the S&P 500 members of that date that
   have a SIC code and a positive market value. Assign each to one of the 17
   Fama-French industries from its SIC code.
2. SIC ranges (our transcription of French's 17-industry definitions). Food:
   100-299, 700-799, 900-999, 2000-2099, 5140-5159, 5180-5182, 5191. Mines:
   1000-1099, 1200-1299, 1400-1499, 5050-5052. Oil: 1300-1389, 2900-2912,
   5170-5172. Clothing: 2200-2295, 2297-2399, 3020-3021, 3100-3111, 3130-3151,
   3963-3965, 5130-5139. Durables: 2510-2519, 2590-2599, 3060-3099, 3630-3639,
   3650-3652, 3860-3873, 3910-3915, 3930-3949, 3960-3962, 5020-5023, 5064,
   5094, 5099. Chemicals: 2800-2829, 2860-2899, 5160-5169. Drugs, soap,
   perfume, tobacco: 2100-2199, 2830-2844, 5120-5122, 5194. Construction:
   800-899, 1500-1799, 2400-2459, 2490-2499, 2850-2859, 2950-2952, 3200-3299,
   3420-3433, 3440-3442, 3446-3452, 5030-5039, 5070-5078, 5198, 5210-5259.
   Steel: 3300-3399. Fabricated products: 3410-3412, 3443-3444, 3460-3499.
   Machinery: 3510-3536, 3538-3629, 3660-3693, 3695-3699, 3810-3839, 3950-3955,
   5060, 5063, 5065, 5080-5081. Cars: 2296, 3010-3011, 3537, 3647, 3694,
   3700-3716, 3750-3751, 3790-3792, 3799, 5010-5015. Transportation: 3720-3732,
   3740-3743, 3760-3769, 3795, 4000-4013, 4100-4299, 4400-4799. Utilities:
   4900, 4910-4911, 4920-4925, 4930-4932, 4939-4942. Retail: 5260-5999.
   Finance: 6000-6999. Other: every remaining code.
3. June formation: industry portfolios are formed at the end of June and kept
   from July to the following June. The portfolio for a month consists of the
   stocks that have a price at the last session of the preceding June. They are
   value-weighted by their market value at that June month-end, and the weights
   then move with prices until the next June. June market value is the market
   value on the decision date times (close at that June month-end / close on the
   decision date) (our choice). For months that come before the first June in
   the price data, the first available month-end is used instead (our choice).
4. Past monthly industry returns: month-end prices are the adjusted closes of
   the last session of each calendar month. For each past month, an industry's
   return is the average of the monthly returns of its June-formed stocks that
   have prices at both month-ends, weighted by June market value times (close at
   the previous month-end / close at the formation month-end). The stocks
   considered are the members on the decision date (our choice).
5. For each past month, subtract the equal-weighted average of that month's
   available industry returns from each industry's return.
6. Signal: at the last session of a month, each industry's score is the average
   of its demeaned returns in the coming calendar month over the previous 20
   years, using all years available up to 20 and requiring at least 5. No month
   is skipped otherwise.
7. Rank the industries that have a score and at least one stock in the portfolio
   for the coming month. Buy the two with the highest scores and short the two
   with the lowest. If fewer than 10 industries qualify (our choice), hold
   nothing.
8. Weights: each long industry gets +50% of NAV and each short industry -50%
   (equal split between the two industries, our choice), so each side is 100%
   and gross exposure is 200%. Within an industry the weight is split across the
   June-formed stocks for the coming month, in proportion to June market value
   carried forward by each stock's price change to the decision date.
9. Rebalance at the last session of every month and hold the positions for the
   following month. At the end of June the new formation applies to the July
   holdings.

Implementation notes
* All past prices are used (expanding = True), capped at the 20 most recent
  same-month observations. lookback = 1260 sessions (about 5 years) is the least
  history at which 5 same-month returns can exist.
* The weight of a stock in a past month reduces to market value today * close
  (previous month-end) / close today. In the traded portfolio, June market value
  carried forward to the decision date reduces to market value today.
* Month-end prices are the closes on each month's last session, never
  forward-filled.
* A decision that is not a month-end (the engine's forced first decision) builds
  the portfolio of the last month-end: the target is the current month and only
  earlier, complete months enter the signal. Market values are those of the
  decision date.
* Score ties are broken by the order in which the industries are listed.
* Each share class of a company is treated as its own stock, with the market
  value the engine reports for it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# Inclusive SIC ranges, in the order the industries are listed in the rules.
INDUSTRY_RANGES: tuple[tuple[tuple[int, int], ...], ...] = (
    # Food
    ((100, 299), (700, 799), (900, 999), (2000, 2099), (5140, 5159), (5180, 5182), (5191, 5191)),
    # Mines
    ((1000, 1099), (1200, 1299), (1400, 1499), (5050, 5052)),
    # Oil
    ((1300, 1389), (2900, 2912), (5170, 5172)),
    # Clothing
    ((2200, 2295), (2297, 2399), (3020, 3021), (3100, 3111), (3130, 3151), (3963, 3965), (5130, 5139)),
    # Durables
    ((2510, 2519), (2590, 2599), (3060, 3099), (3630, 3639), (3650, 3652), (3860, 3873), (3910, 3915),
     (3930, 3949), (3960, 3962), (5020, 5023), (5064, 5064), (5094, 5094), (5099, 5099)),
    # Chemicals
    ((2800, 2829), (2860, 2899), (5160, 5169)),
    # Drugs, soap, perfume, tobacco
    ((2100, 2199), (2830, 2844), (5120, 5122), (5194, 5194)),
    # Construction
    ((800, 899), (1500, 1799), (2400, 2459), (2490, 2499), (2850, 2859), (2950, 2952), (3200, 3299),
     (3420, 3433), (3440, 3442), (3446, 3452), (5030, 5039), (5070, 5078), (5198, 5198), (5210, 5259)),
    # Steel
    ((3300, 3399),),
    # Fabricated products
    ((3410, 3412), (3443, 3444), (3460, 3499)),
    # Machinery
    ((3510, 3536), (3538, 3629), (3660, 3693), (3695, 3699), (3810, 3839), (3950, 3955), (5060, 5060),
     (5063, 5063), (5065, 5065), (5080, 5081)),
    # Cars
    ((2296, 2296), (3010, 3011), (3537, 3537), (3647, 3647), (3694, 3694), (3700, 3716), (3750, 3751),
     (3790, 3792), (3799, 3799), (5010, 5015)),
    # Transportation
    ((3720, 3732), (3740, 3743), (3760, 3769), (3795, 3795), (4000, 4013), (4100, 4299), (4400, 4799)),
    # Utilities
    ((4900, 4900), (4910, 4911), (4920, 4925), (4930, 4932), (4939, 4942)),
    # Retail
    ((5260, 5999),),
    # Finance
    ((6000, 6999),),
)
OTHER = len(INDUSTRY_RANGES)       # every remaining code
N_INDUSTRIES = OTHER + 1
N_CODES = 10_000


def _sic_table() -> np.ndarray:
    table = np.full(N_CODES, OTHER, dtype=int)
    for industry, ranges in enumerate(INDUSTRY_RANGES):
        for low, high in ranges:
            table[low:high + 1] = industry
    return table


SIC_TO_INDUSTRY = _sic_table()

JUNE = 5                  # month number counted from 0
MAX_YEARS = 20
MIN_YEARS = 5
MIN_INDUSTRIES = 10
N_SIDE = 2
# 50% of NAV per industry; the tiny haircut keeps rounding from pushing gross above 200%.
INDUSTRY_WEIGHT = 0.5 * (1.0 - 1e-12)


def _formation_month(month: int, first_month: int) -> int:
    """Latest June that ends before ``month`` begins, else the first month in the data."""
    year, number = divmod(month, 12)
    june = (year if number > JUNE else year - 1) * 12 + JUNE
    return max(june, first_month)


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 1260
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        accounts = ctx.accounts
        if accounts is None:
            return {}

        # Months are numbered year * 12 + month - 1, so consecutive months differ by 1.
        month_id = (prices.index.year * 12 + prices.index.month - 1).to_numpy()
        first_month = int(month_id[0])
        current_month = int(month_id[-1])
        target = current_month + 1 if ctx.is_month_end else current_month

        # Rows holding the last session of each complete month before the target month.
        month_ends = np.flatnonzero(np.append(np.diff(month_id) != 0, True))
        month_ends = month_ends[month_id[month_ends] < target]
        if len(month_ends) < 2:
            return {}

        values = prices.to_numpy(dtype=float)
        closes = values[month_ends]          # row k = month first_month + k
        today = values[-1]

        market_cap = accounts.market_cap.reindex(prices.columns).to_numpy(dtype=float)
        sic = pd.to_numeric(accounts.industry.reindex(prices.columns), errors="coerce").to_numpy(dtype=float)
        valid = np.isfinite(sic) & np.isfinite(market_cap) & (market_cap > 0) & np.isfinite(today) & (today > 0)
        codes = np.where(np.isfinite(sic), sic, 0).astype(int)
        industry = np.where(
            (codes >= 0) & (codes < N_CODES), SIC_TO_INDUSTRY[np.clip(codes, 0, N_CODES - 1)], OTHER
        )

        # Demeaned industry returns in the target calendar month of earlier years.
        total = np.zeros(N_INDUSTRIES)
        count = np.zeros(N_INDUSTRIES, dtype=int)
        for years_back in range(1, MAX_YEARS + 1):
            month = target - 12 * years_back
            k = month - first_month
            if k < 1:                        # no previous month-end for this or any earlier year
                break
            formed = closes[_formation_month(month, first_month) - first_month]
            previous = closes[k - 1]
            current = closes[k]
            usable = valid & np.isfinite(formed) & np.isfinite(previous) & np.isfinite(current)
            if not usable.any():
                continue
            # June market value * close(previous) / close(formation).
            weight = market_cap[usable] * previous[usable] / today[usable]
            returns = current[usable] / previous[usable] - 1.0
            weight_sum = np.bincount(industry[usable], weights=weight, minlength=N_INDUSTRIES)
            return_sum = np.bincount(industry[usable], weights=weight * returns, minlength=N_INDUSTRIES)
            available = weight_sum > 0
            industry_return = return_sum[available] / weight_sum[available]
            total[available] += industry_return - industry_return.mean()
            count[available] += 1

        # Stocks in the portfolio for the target month.
        formed = closes[_formation_month(target, first_month) - first_month]
        held = valid & np.isfinite(formed)
        held_value = np.bincount(industry[held], weights=market_cap[held], minlength=N_INDUSTRIES)

        qualified = [i for i in range(N_INDUSTRIES) if count[i] >= MIN_YEARS and held_value[i] > 0]
        if len(qualified) < MIN_INDUSTRIES:
            return {}
        score = {i: total[i] / count[i] for i in qualified}
        ranked = sorted(qualified, key=lambda i: (-score[i], i))

        result: dict[str, float] = {}
        for side, chosen in ((1.0, ranked[:N_SIDE]), (-1.0, ranked[-N_SIDE:])):
            for i in chosen:
                for column in np.flatnonzero(held & (industry == i)):
                    share = market_cap[column] / held_value[i]
                    result[prices.columns[column]] = float(side * INDUSTRY_WEIGHT * share)
        return result
