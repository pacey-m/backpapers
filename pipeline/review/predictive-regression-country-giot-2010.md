# Stock Market Timing with a Relative T-Bill Yield Predictive Regression (`predictive-regression-country-giot-2010`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: On the statistical and economic performance of stock return predictive regression models: an international perspective (Pierre Giot, Mikael J. K. Petitjean, 2011). https://doi.org/10.1080/14697680903468971
- Found by: openalex (`doi:10.1080/14697680903468971`); text used: full text (https://research.dial.uclouvain.be/bitstreams/b8752302-c3f6-4d62-8dcd-822894ba425b/download), read in memory, references and proofs removed (3,302 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's strongest predictor, the T-bill yield relative to its 12-month average, and its monthly regression timing rule can be computed for the US from SPY prices and the ^IRX yield. The other nine countries need local interest-rate, dividend or earnings series that our data does not hold.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.4539, annual return: None, annual vol: None
- Where: Table 3 (1-month horizon, net of transaction costs), Sharpe ratio panel, predictor STY, OLS row, United States column (last value in the row; column read from the text layout). Out-of-sample period within 1950-2005.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.2, economic analysis); our own choice: SPY and BIL as the instruments
- Rule 2: found in the paper (Section 3, Data); our own choice: including the current month in the average; level rather than log
- Rule 3: found in the paper (Section 2, after Equation (1)); our own choice: nominal instead of real returns; ^IRX/12 as the monthly bill return
- Rule 4: found in the paper (Section 2, Equation (1))
- Rule 5: found in the paper (Section 2.1, footnote 1); our own choice: window limited to the engine's history; minimum of 15 observations
- Rule 6: found in the paper (Section 2.1); our own choice: applying the truncation to the trading rule
- Rule 7: found in the paper (Section 2.2); our own choice: tie goes to bills

## Notes from extraction to coding
Build month-end series from the daily window: the last row of each calendar month, with ^IRX forward-filled over gaps. On a month-end decision date the current row is that month's value. The first month in the window may be partial, but its last session is still a valid month-end.

z needs 12 month-end yields. y needs the previous month-end. Regression pairs are (z_s, y_s) -> y_(s+1) with s+1 <= t.

Solve with numpy.linalg.lstsq using an intercept. If beta > 0, set it to 0 without re-estimating. Hold SPY only if f - i_t > 0 (strictly). Return weight 0 for ^IRX. ^IRX can be near zero or slightly negative; no special handling is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review predictive-regression-country-giot-2010 --match yes` (or `--match no --note "..."`)
