# Mean Reversion on a Cointegrated Four-Currency Basket (`fx-basket-reversion-sharma-2017`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Using Macroeconomic Forecasts to Improve Mean Reverting Trading Strategies (Yash Sharma, 2017). https://arxiv.org/abs/1705.08022
- Found by: arxiv (`arxiv:1705.08022`); text used: full text (https://arxiv.org/pdf/1705.08022), read in memory, references and proofs removed (872 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a z-score mean-reversion trade on a cointegrated basket of four dollar currency pairs, with published hedge ratios and thresholds, which our forex data can compute. The macro-forecast overlay it presents as the improvement cannot be rebuilt, so the base strategy is described.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.559, annual return: 0.03983, annual vol: None
- Where: Figure 3 (mean reversion results): the AUDUSD, NZDUSD, CADUSD, JPYUSD basket without the macro overlay, in sample over the paper's data, after transaction costs (APR 3.983%, Sharpe 1.559, max drawdown 3.00%).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.2, Execution (chosen portfolio, before Figure 3))
- Rule 2: found in the paper (Section 2.2, Execution; hedge ratios in the Figure 3 panel title)
- Rule 3: found in the paper (Section 2.2, Execution); our own choice: The window for the mean and standard deviation (January 2008 to June 2014, then fixed) is not stated in the paper.
- Rule 4: found in the paper (Section 2.2, Execution); our own choice: Replaying from 2008-01-01 with a flat start is our choice.
- Rule 5: found in the paper (Section 2.2, Execution)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules take the spread's mean and deviation from 2008–2014 and replay positions from 2008, but available prices start in 2015, so neither can be computed. Use available data only, for example a trailing window equal to the basket's reported 30-day half-life (a choice, as the paper states no window), with the replay starting in 2015. (the paper: "1*AUDUSD−0.52*NZDUSD−1.1*CADUSD−13.66*JPYUSD
Time  (HalfLife is 30 days)")

## Notes from extraction to coding
The strategy needs history back to 2008-01-01 on every decision date. The currency data (ECB reference rates) start in 1999, so ask for all history so far (an expanding window), not the 2015 start that applies to Yahoo tickers. If a fixed length must be declared, it has to be long enough that 2008-01-01 is still visible at the latest date (about 5,500 weekdays). If the data handed to the code do not reach back to early January 2008, report this as an error. Do not compute m and s from a truncated or substitute window, and do not silently stay flat.

m and s use only data from 2008-01-01 to 2014-06-30 (ddof = 1). Forward-fill any missing rate, and drop days before all four series exist.

Recompute the state by looping over the z series from 2008-01-01 at each call (or cache it deterministically). Apply the exit check first and then the entry check on the same day, so a jump from z < -1 to z > 1 flips long to short. Use strict inequalities.

Return target weights on every decision day, including all zeros when flat.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: AUD_USD is priced only from 2015-01-01: with lookback 2600 the backtest could start only 2024-12-20, leaving 2.0 years (at least config.MIN_BACKTEST_YEARS = 3 needed)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-basket-reversion-sharma-2017 --match yes` (or `--match no --note "..."`)
