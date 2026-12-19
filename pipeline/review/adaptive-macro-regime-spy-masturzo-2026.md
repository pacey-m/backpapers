# Adaptive Macro-Regime Timing of Equity Exposure (price-based proxy) (`adaptive-macro-regime-spy-masturzo-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Adaptive Macro Regimes for Dynamic Equity Allocation (Jim Masturzo, Omid Shakernia, Alex Pickard, 2026). https://doi.org/10.3905/jpm.2026.059
- Found by: openalex (`doi:10.3905/jpm.2026.059`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. The paper's macro panel is not free daily price data, so I implement a market-implied proxy: ETF ratios stand in for macro indicators, are adaptively weighted by recent predictive power for SPY, and are mapped to four regimes that drive SPY exposure.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Resample daily closes to month-end (last session). Drop GLD from the indicators; it is listed but unused, so give it weight 0 or leave it out. Require at least 12 indicator observations plus 12 months of correlation pairs before trading; before that hold 0 (cash). Months where the 12-month std is zero: set z=0. Recompute historical S and regimes with the current weights on each decision date (no stored state). The last month's forward return is unknown and must be excluded from the regime sample.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review adaptive-macro-regime-spy-masturzo-2026 --match yes` (or `--match no --note "..."`)
