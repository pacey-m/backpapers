# Favorite/Longshot and Mean-Reversion Rules on Resolved Kalshi Contracts (`kalshi-favorite-longshot-bixhili-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: The Efficiency Trap: Measurable Ex Post, Not Capturable Ex Ante A Consolidation Study on 420 Resolved Kalshi Markets (Cristina Bixhili, 2026). https://doi.org/10.2139/ssrn.7727149
- Found by: ssrn (`doi:10.2139/ssrn.7727149`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper tests trading rules on prices of individual Kalshi prediction-market contracts, entering two-thirds of the way through each contract's life and holding to resolution. None of the engine's data sources carry contract-level price histories for event contracts, and no ETF, crypto or currency series can stand in for a contract that resolves to 0 or 1.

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
      `python -m pipeline review kalshi-favorite-longshot-bixhili-2026 --match yes` (or `--match no --note "..."`)
