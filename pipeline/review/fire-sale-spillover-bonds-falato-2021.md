# Fire-Sale Spillover Exposure in Corporate Bonds (`fire-sale-spillover-bonds-falato-2021`)

- Outcome: **not_replicable** on 2026-12-20 (AI-generated, unverified)
- Paper: Fire‐Sale Spillovers in Debt Markets (Antonio Falato, Alı Hortaçsu, DAN LI, Chaehee Shin, 2021). https://doi.org/10.1111/jofi.13078
- Found by: openalex (`doi:10.1111/jofi.13078`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal, a fire-sale spillover measure, is built from mutual fund bond-level holdings and investor flows, which no free daily price series can supply. A price-only proxy such as a credit-ETF drawdown would be a different strategy from the one the paper studies.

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
      `python -m pipeline review fire-sale-spillover-bonds-falato-2021 --match yes` (or `--match no --note "..."`)
