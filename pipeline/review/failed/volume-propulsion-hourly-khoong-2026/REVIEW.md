# Volume Propulsion: Beta-Adjusted Candle-Volume Thrust on 15-Minute Bars (`volume-propulsion-hourly-khoong-2026`)

- Outcome: **failed** on 2027-01-01 (AI-generated, unverified)
- Paper: Novel Physics-Inspired Trading Signals from OHLCV Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume Propulsion (Wei Hao Khoong, 2026). https://arxiv.org/abs/2612.08094
- Found by: arxiv (`arxiv:2612.08094#volume-propulsion-beta-adjusted-candle-volume-thrust`); text used: full text (https://arxiv.org/html/2612.08094), read in memory, references and proofs removed (3,551 characters)
- One of several strategies in this paper: Volume Propulsion (beta-adjusted candle-volume thrust): Long-only intraday rule on stocks using SPY as the benchmark. Thrust = candle location (close-open)/(high-low) times log(1+min(relative volume, 5)); its N-bar standardized mean minus beta times normalized SPY drift must reach g_in, together with an up bar. Exit when the net score falls to g_out or below, on a down bar, or at the maximum hold (baseline N=20, g_in=0.75, g_out=0, hold 60 bars).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states Volume Propulsion as an explicit long-only rule with baseline settings and tests it on eight US-listed tickers at intraday intervals, all computable from the engine's intraday OHLCV bars. The per-fold parameter search cannot be reproduced, so the author's baseline settings are used.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 6.1); our own choice: The 15-minute interval (first reported).
- Rule 2: found in the paper (Section 5.5); our own choice: Equal one-eighth slices in one portfolio.
- Rule 3: found in the paper (Section 4.6)
- Rule 4: found in the paper (Section 4.6); our own choice: Window includes bar t; sample standard deviation.
- Rule 5: found in the paper (Section 4.6)
- Rule 6: found in the paper (Section 4.6)
- Rule 7: found in the paper (Section 3.1)
- Rule 8: found in the paper (Section 3.1)
- Rule 9: found in the paper (Section 4.6); our own choice: Holding period counted from the entry fill; re-entry allowed on a later bar.
- Rule 10: found in the paper (Section 5.6)
- Rule 11: found in the paper (Section 3.1)

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules trade only six stocks, each one sixth of NAV, dropping NVDL and TSLL to avoid delaying the backtest. The paper's universe is eight tickers, and both omitted ones are US-listed ETFs with available prices. Trade all eight, in equal slices of one eighth, starting when their histories permit. (the paper: "eight tickers (AAPL, AMZN, META, NFLX, NVDA, NVDL, TSLA, and TSLL)")

## Notes from extraction to coding
Use decision times every 15 minutes from 09:45 to 15:45 plus "close"; on early-close days use only the bars that exist. Do not add an extra bar of lag: bar t is the bar just completed. The first bar of a day has a return against the previous day's last close, which includes the overnight gap; keep it. Beta uses pairs u <= t-1 only, whereas F and the numerator of W include bar t. Evaluate exits before entries, and do not re-enter on the same bar as an exit. Return "no change" when no ticker changes state. When some ticker does change, keep the other held tickers at their current weights if the engine allows it, otherwise set them to 1/8. The stop compares the completed bar's close with the entry price. Take the first decision for a ticker only once there is enough history (at least 41 bars for beta with 40 pairs, and 40 bars for F). NVDL and TSLL have no data before 2022; treat missing bars as undefined features. Handle META's earlier FB ticker history if the data source requires it.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: NVDL: no intraday prices at 2017-12-26 11:00, inside the first decision's lookback; TSLL: no intraday prices at 2017-12-26 11:00, inside the first decision's lookback; NVDL: no trades on 1248 session(s), first 2018-01-02; TSLL: no trades on 1158 session(s), first 2018-01-02

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review volume-propulsion-hourly-khoong-2026 --match yes` (or `--match no --note "..."`)
