# RSI Reversal on Large Caps with GT-Score Walk-Forward Threshold Selection (`gtscore-rsi-sheppert-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The GT-Score: A Robust Objective Function for Reducing Overfitting in Data-Driven Trading Strategies (Alexander Sheppert, 2026). https://arxiv.org/abs/2602.00080
- Found by: arxiv (`arxiv:2602.00080`); text used: full text (https://arxiv.org/html/2602.00080), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests RSI, MACD and Bollinger rules on 50 large S&P 500 stocks, with parameters chosen walk-forward by its GT-Score, and all of this can be computed from daily closes. Entry and exit rules, parameter ranges and parts of the score are not stated, so this is a loose (low-confidence) copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, Dataset and Experimental Environment); our own choice: Point-in-time yearly selection by market value and the full-window history requirement
- Rule 2: found in the paper (Section 2.2, Trading Strategies); our own choice: Period of 14, buy below oversold, sell above overbought, long only, no stops, next-close fill
- Rule 3: found in the paper (Section 2.3, Walk-Forward Validation); our own choice: Calendar-year anchoring, calendar days for the embargo, starting flat
- Rule 4: found in the paper (Section 2.5, Optimization Framework); our own choice: Threshold ranges, seed 42, same pairs for all stocks
- Rule 5: found in the paper (Section 3.4, Minimum Sample Size); our own choice: Round-trip definition, per-trade benchmark, R-squared definition, zero downside target, closing open trades
- Rule 6: found in the paper (Section 3.1, The GT-Score Formulation and Algorithm 1); our own choice: Tie-breaking
- Rule 7: found in the paper (Section 3.4, Minimum Sample Size); our own choice: Size and additive form of the penalty, handling of pairs that cannot be scored
- Rule 8: found in the paper (Section 2.3, Walk-Forward Validation); our own choice: Combining overlapping 2-year windows as two equally weighted groups
- Rule 9: our own choice: Equal fixed slots, cash when not long, handling of index leavers, trading only on changes

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules draw the RSI period (2 to 21) along with the two thresholds. The paper's strategy list makes only RSI's overbought/oversold thresholds optimisable, while naming periods or lookbacks for MACD and Bollinger. Fix the period at Wilder's standard 14 and search only the two thresholds. (the paper: "A momentum oscillator with optimizable overbought/oversold thresholds")

## Notes from extraction to coding
Universe is SP500_ACCOUNTS; only the market value is needed from the accounts, and the columns change over time. Wilder RSI with period 14: seed the average gain and loss with the simple mean of the first 14 changes, then avg = (prev*13 + x)/14; RSI = 100 if the average loss is 0. Compute RSI using any closes available before the window; for the first window (starting 2016) the first 14 sessions give no signal.

Selection and optimisation happen once per year; cache them by year. The call for a later date only contains that day's members, so store each year's 50 tickers and chosen thresholds when first computed, using only data up to the selection date. If a group has to be rebuilt on a call after its selection date (no stored state), use today's members, approximate market value at the selection date as today's market value times price_then / price_now, and truncate prices at the selection date before optimising.

Positions are stateless: rebuild each stock's long/flat state by running the signal from the group's start date (first signal evaluated on the start date, filled at the next close) up to the decision date. The returned weights are the targets decided at today's close.

Group Y is selected on the last session of year Y-1, is active from the first session at least 30 calendar days later, and ends when group Y+2 starts. The first group is Y = 2020. Return all zeros before it starts.

Score edge cases: N < 2 or sigma = 0 means the pair is excluded (infinite loss); if all 25 are excluded the stock's slot stays in cash. The 1,000,000 penalty for N < 50 is added to the piecewise loss, so failing pairs are still ranked by that loss. If all trades win, sigma_d = 0 and the 1e-6 term applies as written; the resulting loss can be very large in size, so apply the penalty as a two-level sort (first whether N >= 50, then loss) to keep it from being outweighed. r2 = 0 if the equity series is constant. Draw the 25 pairs with np.random.RandomState(42): for each pair draw oversold randint(15, 46), then overbought randint(55, 86). Vectorise across stocks where possible.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review gtscore-rsi-sheppert-2026 --match yes` (or `--match no --note "..."`)
