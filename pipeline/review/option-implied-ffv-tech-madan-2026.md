# Option-Implied Copula Portfolio with Conservative Valuation (Tech Stocks) (`option-implied-ffv-tech-madan-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: Multi-Asset Investment Theory Based on Option Implied Marginal Return Distributions, Physical Dependency Modelling and Financial Finance Valuation Objectives (Dilip B. Madan, King Wang, 2026). https://doi.org/10.1080/1350486x.2026.2752573
- Found by: openalex (`doi:10.1080/1350486x.2026.2752573`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's signal depends on marginal return distributions implied by option prices for each stock, and no free daily price series can supply those even approximately. Copula dependence could be estimated from prices, but the expected-return input that drives the allocation comes entirely from option data.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review option-implied-ffv-tech-madan-2026 --match yes` (or `--match no --note "..."`)
