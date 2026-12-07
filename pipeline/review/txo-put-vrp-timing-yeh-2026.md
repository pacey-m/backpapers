# Timing Delta-Hedged Taiwan Index Puts with Realized Variance (`txo-put-vrp-timing-yeh-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: The Boundaries of Index Option Return Predictability: Evidence from Taiwan (Zong-Wei Yeh, Pin-Chi Chen, Tzu-Chieh Lin, Xian-Ji Kuang, 2026). https://doi.org/10.2139/ssrn.7748438
- Found by: ssrn (`doi:10.2139/ssrn.7748438`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy times monthly delta-hedged at-the-money TXO (Taiwan index) put positions. Its returns are option returns, which need option prices and implied volatilities that no free daily price series provides. The realized-variance signal could be computed from prices, but the instrument it trades cannot be built with the engine's data.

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
      `python -m pipeline review txo-put-vrp-timing-yeh-2026 --match yes` (or `--match no --note "..."`)
