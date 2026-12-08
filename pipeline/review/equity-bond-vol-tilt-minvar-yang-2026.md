# Minimum-Variance ETF Portfolio with Understated Equity Risk (`equity-bond-vol-tilt-minvar-yang-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Volatility Forecast Errors and Portfolio Exposure (Fuli Yang, 2026). https://doi.org/10.5281/zenodo.24018604
- Found by: openalex (`doi:10.5281/zenodo.24018604`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a long-only minimum-variance allocation across five asset-class ETFs in which equity risk is deliberately understated relative to bond risk, shifting capital from bonds to equities. This can be computed from daily ETF prices. Only the abstract is available, so the universe, lookback and size of the adjustment are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pct_change on adjusted closes and drop the first NaN row. Require 252 return observations; before that, return no weights (cash). If an asset is removed in the active-set loop and only one asset remains, give it weight 1. Use numpy.linalg.solve rather than an explicit inverse; if the matrix is singular, add 1e-10 to the diagonal. Make the scale factor and lookback module-level constants (K_EQUITY = 0.75, LOOKBACK = 252).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review equity-bond-vol-tilt-minvar-yang-2026 --match yes` (or `--match no --note "..."`)
