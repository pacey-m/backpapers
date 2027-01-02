# Inverse Pairs Trading in Commodity Futures (48-Month Formation, 15-Month Trading) (`inverse-pairs-commodity-zhang-2020`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Do momentum and reversal strategies work in commodity futures? A comprehensive study (Hanxiong Zhang, Andrew Urquhart, 2020). https://doi.org/10.1108/rbf-05-2019-0067
- Found by: openalex (`doi:10.1108/rbf-05-2019-0067#inverse-pairs-trading-in-commodity-futures-48-month-formatio`); text used: full text (https://openresearch.surrey.ac.uk/view/delivery/44SUR_INST/12147159820002346/13147159810002346), read in memory, references and proofs removed (11,033 characters)
- One of several strategies in this paper: Inverse pairs trading in commodity futures (48-month formation, 15-month trading): Each month, pick the 5 commodity futures pairs whose normalised daily prices were closest over the past 48 months; during the next 15 months, when a pair diverges by more than 2 formation-period standard deviations, buy the higher-priced leg and short the lower-priced one until they converge or the period ends. Checked daily, with committed-capital equal weights per pair and overlapping monthly cohorts.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests the inverse of distance-based pairs trading, and its 48-month formation, 15-month trading version can be built from daily data on 23 of its 29 commodity futures. It is a daily spread-divergence signal, distinct from the library's 3-month cross-sectional momentum entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data); our own choice: 23 available markets, front-contract futures in place of S&P GSCI indices
- Rule 2: found in the paper (Section 3.1.1); our own choice: month-end formation dates and the requirement of full history in the window
- Rule 3: found in the paper (Section 3.1.1); our own choice: removal of duplicate pairs
- Rule 4: found in the paper (Section 3.1.1); our own choice: re-normalising both legs at the formation month-end
- Rule 5: found in the paper (Section 3.1.1); our own choice: no new entry on the last session
- Rule 6: found in the paper (Introduction, first main finding)
- Rule 7: found in the paper (Section 3.1.1); our own choice: convergence defined as the spread reaching zero or changing sign
- Rule 8: found in the paper (Section 3.1.1, equations (4) and (5))
- Rule 9: found in the paper (Section 3.1.1)
- Rule 10: found in the paper (Section 3.1.3); our own choice: netting positions by market
- Rule 11: our own choice: next-close execution, resetting targets only on changes, and the gross exposure cap of 2

## Notes from extraction to coding
History needed is 48 months of formation plus 15 months of overlapping trading (about 63 month-ends, roughly 1,340 sessions, from 2012 data). Request all of it. If the formation windows of all 15 live cohorts are not yet available, hold cash.

The function can be stateless. On each date, rebuild the 15 live cohorts (the formation month-ends whose trading period includes that date) and simulate each pair's open/closed state day by day from its trading start. Caching each cohort's pair selection by formation month-end is safe.

On the last session of month m, the cohort formed at m-15 is flat (it closes), and the cohort formed at m has no positions yet.

Month-end means the last NYSE session of the month. Forward-fill short gaps in prices. A market is eligible if it has a price at or before the window's first date and no long gap inside the window.

Use the sample standard deviation (ddof=1) for sigma. sigma is the plain standard deviation of the formation spread, and the trigger is |d| > 2*sigma with d not demeaned.

Leg value is P_t / P_signal_day, so it is 1 on the signal day.

To decide on 'no change', compare today's set of (cohort, pair, direction, entry date) with the previous session's set, recomputed the same way. On the first call, or whenever nothing is held but the target is non-zero, return the targets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review inverse-pairs-commodity-zhang-2020 --match yes` (or `--match no --note "..."`)
