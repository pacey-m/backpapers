"""Gold timing by currency and inflation regimes.

Paper: Suvak, C., Johnson, M., Bhansali, V., Chang, L. and Holdom, J. (2025),
"Mining Gold for Regimes", The Journal of Alternative Investments.
doi:10.3905/jai.2025.1.242

The regime definitions below are a proxy for the paper's idea, not its actual
procedure (see meta.json "replication").

Rules (meta.json "rules"):
1. Decide on the last trading session of each month, using adjusted daily closes
   up to and including that day.
2. Compute daily simple returns of GLD, UUP and DBC. Over the last 252 daily
   returns, compute the Pearson correlation of GLD with UUP and of GLD with DBC.
3. Form the inflation-expectations proxy as the daily ratio of the TIP adjusted
   close to the IEF adjusted close.
4. For both UUP and the TIP/IEF ratio, take the month-end values and compute the
   simple average of the last 10 month-end values, including the current one.
5. Currency regime: active if the GLD-UUP correlation is below -0.2 and the
   current month-end UUP close is below its 10-month average (weakening dollar).
6. Inflation-hedge regime: active if the GLD-DBC correlation is above 0.2 and the
   current month-end TIP/IEF ratio is above its 10-month average (rising
   inflation expectations).
7. If either regime is active, set the GLD weight to 1.0 (100% of NAV).
   Otherwise set it to 0 and hold cash.
8. UUP, TIP, IEF and DBC always have zero weight. No short positions and no
   leverage.
9. The strategy is expected to be out of gold for roughly a third of the time or
   more.

Implementation notes
* The five series are aligned on common dates (rows with any missing value are
  dropped) before returns, the ratio and month-end values are computed.
* Month-end values are the last close of each calendar month in the window, so
  the decision date is the current month-end. (At the engine's one forced initial
  decision, which is not a month-end, the latest close stands in for it.)
* With fewer than 253 daily prices or 10 month-end values, hold cash.
* All comparisons are strict. An undefined correlation leaves its regime inactive.
* Rule 9 describes the expected behaviour; it is not a constraint and nothing
  enforces it.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

CORR_WINDOW = 252
SMA_MONTHS = 10
CURRENCY_CORR_MAX = -0.2
INFLATION_CORR_MIN = 0.2
GOLD_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["GLD", "UUP", "TIP", "IEF", "DBC"]
    rebalance = "M"
    lookback = 270

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}

        data = prices[self.universe].dropna()
        if len(data) < CORR_WINDOW + 1:
            return target

        month_end = data.groupby(data.index.to_period("M")).last()
        if len(month_end) < SMA_MONTHS:
            return target

        returns = data[["GLD", "UUP", "DBC"]].pct_change().iloc[-CORR_WINDOW:]
        corr_dollar = float(returns["GLD"].corr(returns["UUP"]))
        corr_commodity = float(returns["GLD"].corr(returns["DBC"]))

        dollar = month_end["UUP"].iloc[-SMA_MONTHS:]
        ratio = (month_end["TIP"] / month_end["IEF"]).iloc[-SMA_MONTHS:]

        currency_regime = (
            corr_dollar < CURRENCY_CORR_MAX
            and float(dollar.iloc[-1]) < float(dollar.mean())
        )
        inflation_regime = (
            corr_commodity > INFLATION_CORR_MIN
            and float(ratio.iloc[-1]) > float(ratio.mean())
        )

        if currency_regime or inflation_regime:
            target["GLD"] = GOLD_WEIGHT
        return target
