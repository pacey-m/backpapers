# Return-Weighted 6-Month Relative Strength Across Futures (`relative-strength-futures-conrad-1998`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: An Anatomy of Trading Strategies (Jennifer S. Conrad, Gautam Kaul, 1998). https://doi.org/10.1093/rfs/11.3.489
- Found by: openalex (`doi:10.1093/rfs/11.3.489#relative-strength-across-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Relative strength across futures: Monthly, apply the 6-month return-minus-average weighting to futures on equity indices, Treasuries, energy, metals, grains, livestock and currencies (ES=F, ZN=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F and similar), long relative winners and short relative losers.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's return-minus-average relative-strength weighting at a 6-month horizon needs only past returns, so it can be applied directly to daily futures settlements across asset classes. It is distinct from a stock-based main entry because it trades different markets.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Group the daily closes in the window by calendar month and take the last non-missing close of each market within each month (NaN if the month has none). The current month is the one containing the decision date. Twelve month-end observations are enough for all six cohorts (formation dates t to t-5, each looking back six month-ends). For each cohort, set ineligible markets to 0 before averaging across cohorts. To avoid floating-point breaches of the gross limit of 2, multiply the final weights by min(1, 2 / sum of absolute weights), or by a factor such as 0.999999. Return a weight for every instrument (0 where none). Do not use price levels other than in ratios.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review relative-strength-futures-conrad-1998 --match yes` (or `--match no --note "..."`)
