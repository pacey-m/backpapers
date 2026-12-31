# Overreaction-Count Gap Rule on Commodity Futures (`overreaction-count-gap-commodities-plastun-2018`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Exploring frequency of price overreactions in the Ukrainian stock market (Alex Plastun, Інна Макаренко, Lyudmila Khomutenko, Yanina V. Belinska, Maryna D. Domashenko, 2018). https://doi.org/10.21511/imfi.15(3).2018.13
- Found by: openalex (`doi:10.21511/imfi.15(3).2018.13#overreaction-count-gap-rule-on-commodity-futures`); text used: full text (https://web.archive.org/web/2id_/https://businessperspectives.org/images/pdf/applications/publishing/templates/article/assets/10796/imfi_2018_03_Plastun.pdf), read in memory, references and proofs removed (3,791 characters)
- One of several strategies in this paper: Overreaction-count gap rule on commodity futures: The same monthly regression of return on counts of daily moves beyond 4%, with long or short trades on large gaps and exit at the implied price, applied separately and equal-weighted to CL=F, BZ=F, NG=F, RB=F, HO=F and SI=F, with daily checks.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper sets out this rule itself: compare the index with the value implied by a regression of returns on counts of positive and negative overreaction days, buy if undervalued, sell if overvalued, and close when the gap disappears. It needs only daily closes, so it can be applied unchanged to energy and silver futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The six futures and applying the rule to each independently
- Rule 2: found in the paper (Section 3, p. 160)
- Rule 3: found in the paper (Section 3, pp. 164-165, Table 6 and equation 4); our own choice: Rolling window of 24 to 33 completed months; monthly frequency inferred from the paper's monthly overreaction data
- Rule 4: found in the paper (Section 3, p. 165); our own choice: Measuring the current value as the month-to-date return with month-to-date counts
- Rule 5: found in the paper (Section 3, p. 165); our own choice: Threshold of one residual standard deviation
- Rule 6: found in the paper (Section 3, pp. 165-166); our own choice: Exit when the gap reaches or crosses zero; same-day re-entry
- Rule 7: our own choice: Starting each month flat
- Rule 8: our own choice: Weights of one sixth, daily checks, no trade when positions are unchanged

## Notes from extraction to coding
Make the function stateless. For each future, replay the current calendar month's sessions in order up to today, starting flat, using the coefficients and s fitted on completed months before this month (they are fixed within a month). This gives today's position. Do the same up to the previous session of the same month (all flat if today is the first session of the month) and compare. For the first session of a month, compare with the final replayed state of the previous month, using the previous month's own fit. Return 'no change' if all six positions match, otherwise the full weight vector.

Build monthly observations only from months whose previous month-end close is inside the history window. Drop the first, partial month of the window. Use numpy lstsq, which handles a zero or collinear count column. If s is zero or not finite, stay flat. Treat non-positive or missing prices as missing: skip that return and hold the state for that day. Each future is handled on its own, so one with too little history does not block the others.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review overreaction-count-gap-commodities-plastun-2018 --match yes` (or `--match no --note "..."`)
