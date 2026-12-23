# Mixed-Asset Portfolio with a 15% Real Estate Sleeve (`realestate-mixed-asset-alloc-delfim-2019`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Real Estate in Mixed-Asset Portfolios for Various Investment Horizons (Jean‐Christophe Delfim, Martin Edward Ralph Hoesli, 2019). https://doi.org/10.3905/jpm.2019.45.7.141
- Found by: openalex (`doi:10.3905/jpm.2019.45.7.141`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a mixed-asset portfolio with a 10-20% real estate sleeve plus commodities, which can be tested as a static multi-asset ETF allocation with a REIT ETF in place of direct real estate. It is a pure allocation scheme, but it is buildable.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Static weights with month-end rebalancing. The first decision is the first month-end after the warm-up. Weights sum to exactly 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review realestate-mixed-asset-alloc-delfim-2019 --match yes` (or `--match no --note "..."`)
