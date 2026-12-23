# Quarterly Seasonal Momentum in Stock Option Returns (`variance-seasonal-option-heston-2026`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: The Variance Premium and Seasonal Momentum in Option Returns (Steven L. Heston, Christopher S. Jones, Mehdi Khorram, S Y Li, Haitao Mo, 2026). https://doi.org/10.1093/rfs/hhag057
- Found by: openalex (`doi:10.1093/rfs/hhag057`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the past returns of individual-stock option portfolios at quarterly lags, which are traded through options. That needs option price data that free daily closes cannot supply, and the abstract gives no stock-only version of the rule.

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
      `python -m pipeline review variance-seasonal-option-heston-2026 --match yes` (or `--match no --note "..."`)
