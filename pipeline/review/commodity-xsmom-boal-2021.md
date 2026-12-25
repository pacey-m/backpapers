# Cross-Sectional Momentum in Commodity Futures (`commodity-xsmom-boal-2021`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Rethinking Commodities (Fiona Boal, Jim Wiederhold, 2021). https://doi.org/10.3905/jai.2021.1.132
- Found by: openalex (`doi:10.3905/jai.2021.1.132#commodity-cross-sectional-momentum`); text used: abstract only (no open full text)
- One of several strategies in this paper: Commodity cross-sectional momentum: Monthly, rank the same commodity futures by their past 12-month return, go long the top third and short the bottom third with equal weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A cross-sectional momentum rule on commodity futures needs only daily futures prices, which the engine has. Only the abstract is available, so the portfolio details are standard assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Resample each column to calendar month with the last non-missing value (do not forward-fill across months). The decision date's month counts as the current month-end. Require the t and t-12 monthly values to be present and positive; gaps in intermediate months are allowed. Index the t-12 value by calendar month, not by row count after dropping missing values. Return a weight of 0 for every market not selected. On the first decision no special handling is needed, since futures history starts in 2012.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-xsmom-boal-2021 --match yes` (or `--match no --note "..."`)
