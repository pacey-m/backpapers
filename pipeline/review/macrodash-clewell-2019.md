# Macro Dashboard Pair Trades for Tactical Asset Allocation (`macrodash-clewell-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Practical Applications of Macroeconomic Dashboards for Tactical Asset Allocation (David Clewell, Chris Faulkner-MacDonagh, David Giroux, Sébastien Page, Charles Shriver, 2019). https://doi.org/10.3905/pa.6.4.317
- Found by: openalex (`doi:10.3905/pa.6.4.317`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core idea, tilting asset-class pair trades according to the level and direction of macro factors, can be approximated with market-based factors available on Yahoo and liquid ETFs. Only the abstract is available, so the factors, pairs and estimation method are assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the ETF trading sessions as the index and forward-fill ^TNX, ^IRX and ^VIX onto it. Drop leading sessions where any series is missing. The median is computed once per decision over the available window and applied to all sessions in it. Past observations s must have a defined direction state (index at least 63) and s+252 no later than the last index. A current change of exactly zero counts as 'falling', and a level equal to the median counts as 'low'. Return the full weight vector each month, with zeros where no position is held.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macrodash-clewell-2019 --match yes` (or `--match no --note "..."`)
