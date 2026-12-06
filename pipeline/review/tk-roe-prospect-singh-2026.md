# Prospect Theory Value of Return on Equity (India) (`tk-roe-prospect-singh-2026`)

- Outcome: **not_replicable** on 2026-12-06 (AI-generated, unverified)
- Paper: Narrow framing on fundamentals: Prospect theory and stock returns in India (Misal Singh, 2026). https://doi.org/10.1016/j.pacfin.2026.103447
- Found by: openalex (`doi:10.1016/j.pacfin.2026.103447`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0927538X2600394X/pdf)
- Model: claude-opus-5-5
- Decision: not_replicable. The core signal is a cumulative prospect theory value computed from twenty quarters of each stock's return on equity, which needs quarterly accounting data for Indian stocks. No free daily price series can provide or approximate this.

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
      `python -m pipeline review tk-roe-prospect-singh-2026 --match yes` (or `--match no --note "..."`)
