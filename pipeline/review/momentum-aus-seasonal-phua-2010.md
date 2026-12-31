# January and July Momentum Reversal (Loser Rebound) (`momentum-aus-seasonal-phua-2010`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: The influence of time, seasonality and market state on momentum: insights from the Australian stock market (Victor Phua, Howard Chan, Robert W. Faff, Robert S. Hudson, 2010). https://doi.org/10.1080/09603107.2010.510463
- Found by: openalex (`doi:10.1080/09603107.2010.510463#january-and-july-loser-rebound`); text used: full text (https://outputs.ncl.ac.uk/articles/journal_contribution/The_Influence_of_Time_Seasonality_and_Market_State_on_Momentum_Insights_from_the_Australian_Stock_Market/34133145/1/files/69710706.pdf), read in memory, references and proofs removed (5,174 characters)
- One of several strategies in this paper: January and July loser rebound: Only during January and July, buy the decile of S&P 500 stocks with the worst 26-week return and short the best decile (equal weights, one-week skip), reflecting the paper's sharp momentum reversals after tax year-ends; flat in other months.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper shows that its 6-month/6-month momentum strategy loses heavily in January and July because past losers rebound, and this can be tested with S&P 500 prices. The authors do not propose the reversed trade as a strategy, so we take their portfolio construction unchanged and trade the opposite side in those two months.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and Methodology)
- Rule 2: found in the paper (Table 1 caption); our own choice: Rounding of the decile size; membership taken on the decision date
- Rule 3: found in the paper (Table 1 caption)
- Rule 4: found in the paper (Section 3, Data and Methodology); our own choice: Reversing the sides (long losers, short winners)
- Rule 5: found in the paper (Section 4.3.1, Monthly Effects); our own choice: Trading the reversed portfolio only in these months
- Rule 6: found in the paper (Section 4.3.1, Monthly Effects); our own choice: Decision and execution timing within the engine

## Notes from extraction to coding
Weekday arithmetic is Monday to Friday only; do not use a holiday calendar. 'Active state starts' means active(d) is true and the current positions are flat. 'Ends' means active(d) is false and positions are open. Using the position state rather than the previous date is robust to holidays. If a Tuesday is a holiday, skip that week's rebalance. Enumerate ranking Wednesdays as calendar dates and map each to sessions in the price index. Require non-NaN closes at both formation sessions, and only give weight to stocks with a valid close on d. If a cohort has fewer than 10 valid stocks or lacks history, skip it and average over the remaining ones. Net each stock's weight across cohorts. The gross exposure is then at most 2; rescale if floating-point error pushes it above 2. About 390 calendar days of history are needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momentum-aus-seasonal-phua-2010 --match yes` (or `--match no --note "..."`)
