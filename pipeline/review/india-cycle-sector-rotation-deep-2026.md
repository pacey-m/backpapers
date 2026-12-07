# Business-Cycle Sector Rotation in Indian Equities (OECD CLI Phases) (`india-cycle-sector-rotation-deep-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Sector Rotation over the Business Cycle in Indian Equity Markets: Identifying Outperforming Sectors and Building and Testing a Rotation Strategy (Akash Deep, 2026). https://doi.org/10.2139/ssrn.7689021
- Found by: ssrn (`doi:10.2139/ssrn.7689021`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The phase signal comes from the OECD Composite Leading Indicator for India, a macro series that no Yahoo ticker carries and that cannot be rebuilt from prices. The traded assets are BSE sector indices, which have no liquid ETF proxies in the engine's data, and Yahoo index tickers may only be used as signals.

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
      `python -m pipeline review india-cycle-sector-rotation-deep-2026 --match yes` (or `--match no --note "..."`)
