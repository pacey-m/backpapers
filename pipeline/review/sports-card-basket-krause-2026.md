# Equal-Weighted Blue-Chip Sports Card Portfolio (`sports-card-basket-krause-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: Tangible Scarcity or Digital Speculation? Benchmarking Blue-chip Sports Cards against Cryptocurrencies and Traditional Assets (David Krause, 2026). https://doi.org/10.2139/ssrn.7714458
- Found by: ssrn (`doi:10.2139/ssrn.7714458`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's portfolio is an equal-weighted buy-and-hold basket of seven graded sports cards, priced from PSA auction sales records. No free daily price series covers these collectibles, even approximately, so the engine cannot trade or value the portfolio.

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
      `python -m pipeline review sports-card-basket-krause-2026 --match yes` (or `--match no --note "..."`)
