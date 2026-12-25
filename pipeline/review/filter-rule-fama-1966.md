# Filter Rule on Individual Stocks (0.5% Filter, Long-Short) (`filter-rule-fama-1966`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Filter Rules and Stock-Market Trading (Eugene F. Fama, Marshall E. Blume, 1966). https://doi.org/10.1086/294849
- Found by: openalex (`doi:10.1086/294849`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The filter rule needs only daily closing prices, so it can be tested on individual stocks using the point-in-time S&P 500 members. Only the start of the paper is available, so the filter size and other details are filled in from the widely documented version of the study.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Loop over sessions and vectorise across stocks with numpy; the window is about 700 rows by about 500 columns. Skip NaNs per stock: a NaN leaves that stock's state, high and low unchanged, and the first non-NaN close initialises high and low. Comparisons are inclusive (>= and <=). In the neutral state the long condition is checked first. Always return a full set of weights (never 'no change'), so that stocks leaving the index are closed. N counts all members with a close on the decision date, including neutral ones.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review filter-rule-fama-1966 --match yes` (or `--match no --note "..."`)
