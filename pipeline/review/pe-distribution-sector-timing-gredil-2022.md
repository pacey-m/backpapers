# Private Equity Distribution Signal for Sector Rotation (`pe-distribution-sector-timing-gredil-2022`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Do Private Equity Managers Have Superior Information on Public Markets? (Oleg R. Gredil, 2022). https://doi.org/10.1017/s0022109021000107
- Found by: openalex (`doi:10.1017/s0022109021000107`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/4455839ED72B59D0E9F9057EAA950902/S0022109021000107a.pdf/div-class-title-do-private-equity-managers-have-superior-information-on-public-markets-div.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is built from private equity fund capital calls, distributions, NAVs and IRRs (Burgiss data) and cannot be reconstructed from any free daily price series. Only the sector-ETF legs of the trade are price data.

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
      `python -m pipeline review pe-distribution-sector-timing-gredil-2022 --match yes` (or `--match no --note "..."`)
