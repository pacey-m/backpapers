# Median-Performer Sector Rotation with Quarterly Rebalancing (`median-sector-rotation-salotra-2026`)

- Outcome: **published** on 2026-11-30 (AI-generated, unverified)
- Paper: Sector Rotation Strategies in the TSX 60: A Comprehensive Analysis of Risk-Adjusted Returns, Machine Learning Applications, and Out-of-Sample Validation (2000–2025) (Gourav Salotra, Eugene Pinsky, 2026). https://doi.org/10.3390/jrfm19010070
- Found by: openalex (`doi:10.3390/jrfm19010070`); text used: open-access PDF (https://www.mdpi.com/1911-8074/19/1/70/pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The core rule is simple: rank sector portfolios by six-month return each quarter and hold the middle-ranked three in equal weight. It can be run on free sector ETF data. The paper's Canadian TSX 60 sector portfolios, built from WRDS constituent data, are replaced by US Select Sector SPDRs, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.922, annual return: 0.153, annual vol: 0.166
- Where: Table 3, 'Optimal Sector' column (also Table 4, first row): sector-level Median selection, equal weighting, quarterly rebalancing, TSX 60, 2000-2025. Figures are gross of transaction costs, and the Sharpe ratio uses an assumed 2% annual risk-free rate.

## Notes from extraction to coding
Build month-ends by grouping the history index by (year, month) and taking the last date in each group. The engine only calls on the last session of each month, so the current date is always a month-end. For the six-month base, take the month-end whose (year, month) is exactly six calendar months before q's (year, month). If that month is missing from the history window, apply the no-data rule (all zeros), though with ~700 sessions this should not happen. Compute the selection at q only from data up to and including q, never later data, even when called at a later month-end. For non-quarter-end calls, b is the first index date strictly after q. Because q is a past quarter-end, b always exists and b <= current date. If b equals the current date (not possible for month-end calls, but guard anyway), return 1/3 each. Sorting: use a stable sort on (-return, ticker) so ties resolve alphabetically. Weights must sum to exactly 1 across the three selected ETFs; all other tickers return 0. Do not keep state between calls; recompute the selection from history each time so the output is deterministic.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review median-sector-rotation-salotra-2026 --match yes` (or `--match no --note "..."`)
