# Turn-of-the-Month Effect in US Stocks (`turn-of-month-ogden-1990`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Turn-of-Month Evaluations of Liquid Profits and Stock Returns: A Common Explanation for the Monthly and January Effects (Joseph P. Ogden, 1990). https://doi.org/10.1111/j.1540-6261.1990.tb02435.x
- Found by: openalex (`doi:10.2307/2328723`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's core claim, a surge in stock returns around each turn of the calendar month, is a pure calendar rule that can be tested with daily prices of a US equity ETF. Only the abstract is available, so the exact holding window is our assumption.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute holidays inside the code for any year using numpy/pandas/math only; Good Friday is Easter Sunday (anonymous Gregorian algorithm) minus 2 days. n can be counted from the price index: the number of index dates in t's year and month up to and including t (the history window always covers the whole current month). R must come from the holiday calendar, never from later index rows. Return the target weight on every call (1.0 or 0.0).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review turn-of-month-ogden-1990 --match yes` (or `--match no --note "..."`)
