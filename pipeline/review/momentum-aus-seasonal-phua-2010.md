# Weekly 6x6 Price Momentum, Winners minus Losers (Australian Study) (`momentum-aus-seasonal-phua-2010`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: The influence of time, seasonality and market state on momentum: insights from the Australian stock market (Victor Phua, Howard Chan, Robert W. Faff, Robert S. Hudson, 2010). https://doi.org/10.1080/09603107.2010.510463
- Found by: openalex (`doi:10.1080/09603107.2010.510463`); text used: full text (https://outputs.ncl.ac.uk/articles/journal_contribution/The_Influence_of_Time_Seasonality_and_Market_State_on_Momentum_Insights_from_the_Australian_Stock_Market/34133145/1/files/69710706.pdf), read in memory, references and proofs removed (5,174 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's main strategy is a 6-month formation, 6-month holding winner-minus-loser decile portfolio that needs only daily prices. It can be run on point-in-time S&P 500 members in place of Australian stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: No Sharpe ratio or annualised figures are reported. Table 1, K=6 (equal-weighted 6x6, 1991-2002) gives an average monthly return of 0.62% (t = 2.35).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and Methodology); our own choice: S&P 500 in place of ASX stocks
- Rule 2: found in the paper (Section 3); our own choice: holiday handling
- Rule 3: found in the paper (Section 3, trading model)
- Rule 4: found in the paper (Table 1 caption)
- Rule 5: found in the paper (Table 1 caption); our own choice: rounding of the decile size
- Rule 6: found in the paper (Section 3)
- Rule 7: found in the paper (Table 1 caption)
- Rule 8: found in the paper (Section 3, end)
- Rule 9: found in the paper (Section 3, footnote 7); our own choice: combining the cohorts in one account and the gross exposure cap of 2
- Rule 10: found in the paper (Table 1 caption); our own choice: zero weight and re-ranking among current members instead of cash at the risk-free rate

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules reset every cohort to equal weights weekly, calling this our choice. The paper measures buy-and-hold returns over each holding period (Section 3, Table 1). Each cohort should start at 1/n per stock, then let weights drift with prices since its entry, without weekly re-equalising. (the paper: "The BHAR is reported because it represents the actual return achieved")

## Notes from extraction to coding
Use calendar-day offsets on the price index, not session counts. A decision day is a session with weekday >= Wednesday whose previous session is either in an earlier ISO week or has weekday < Wednesday. W is that ISO week's Wednesday.

For t + 7 with k = 1, t + 7 equals W. If the decision falls after W because of a holiday, use closes up to the decision date, keeping the 5-day window.

Entry close for cohort k >= 2: let D_k be the decision session of the week whose Wednesday is W - 7(k - 1) (the first session of that ISO week with weekday >= Wednesday). The entry close is the stock's close on the first session after D_k. The latest close is the last non-NaN close up to the decision date. If the entry close is NaN, use the first non-NaN close after it. For k = 1, g = 1.

Do not re-normalise a cohort's long or short leg after drift. Apply the gross cap of 2 only to the final netted weights, and guard against floating-point sums slightly above 2.

Require a close within the last 5 calendar days for any non-zero weight. NaN prices make a stock ineligible for that cohort.

Break ties deterministically, by ticker order. The 26 cohorts need about 52 weeks of history, which the 2016 price start covers before 2018.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momentum-aus-seasonal-phua-2010 --match yes` (or `--match no --note "..."`)
