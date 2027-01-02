# Yield-Curve Slope Timing of Intermediate Treasuries (`forward-curve-bond-timing-wei-2011`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: REVERSE REGRESSIONS AND LONG‐HORIZON FORECASTING (Min Wei, Jonathan H. Wright, 2013). https://doi.org/10.1002/jae.1274
- Found by: openalex (`doi:10.1002/jae.1274`); text used: full text (https://www.federalreserve.gov/pubs/feds/2009/200927/200927pap.pdf), read in memory, references and proofs removed (2,654 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper trades nothing, but it reports that the 10-year minus 1-month slope predicts 12-month excess returns on 5 to 10 year Treasuries with a positive sign, which can be traded plainly. Its forward-rate regressions, the basis of the earlier entry, need 1-year and 3-year yields that our data lack, and its "recent average" threshold is not in the paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 7, notes); our own choice: 13-week bill rate in place of the one-month yield
- Rule 2: found in the paper (Section 4.2); our own choice: Using the sign of the slope with a cut at zero for long against short
- Rule 3: found in the paper (Section 4.2); our own choice: The 12-month horizon among the three, applied as twelve overlapping monthly holdings
- Rule 4: our own choice: Choice of ETFs, equal split, gross exposure and monthly reset are all ours

## Notes from extraction to coding
^TNX and ^IRX are signal-only and must always have weight 0. Both are quoted by Yahoo in percent; check that they share the same scale. Take each month's value as the last available close of each series on or before that month-end session (forward-fill gaps). Build the month-end series from all history up to the decision date, so the first trades can start at the beginning of 2018 using calls from 2017. Do not estimate any regression and do not scale by the size of the slope. Return the target weights at every month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review forward-curve-bond-timing-wei-2011 --match yes` (or `--match no --note "..."`)
