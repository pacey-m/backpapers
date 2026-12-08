# Short Crypto Perpetuals Before Scheduled Token Unlocks (`token-unlock-short-delpino-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: What Survives? A Pre-registered Evaluation of 30 Crypto Perpetual-Futures Anomalies for a Small Retail Account, with Costs, Multiple Testing and Survivorship Controls (Manuel Marco Del Pino, 2026). https://doi.org/10.2139/ssrn.7745838
- Found by: ssrn (`doi:10.2139/ssrn.7745838`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The only rule in the paper that passes the return tests, shorting a token in the seven days before a scheduled supply unlock of at least 1%, depends on a calendar of token-unlock dates and sizes. No free daily price series provides that calendar, and it trades Hyperliquid perpetuals with funding. The paper's other, failed rules include some price-only ideas, which are listed separately.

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
      `python -m pipeline review token-unlock-short-delpino-2026 --match yes` (or `--match no --note "..."`)
