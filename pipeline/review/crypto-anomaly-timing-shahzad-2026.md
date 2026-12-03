# Crypto Market Timing with Anomaly Portfolio Returns (`crypto-anomaly-timing-shahzad-2026`)

- Outcome: **not_replicable** on 2026-12-03 (AI-generated, unverified)
- Paper: Do anomalies predict the cryptocurrency market return? (Syed Jawad Hussain Shahzad, 2026). https://doi.org/10.1016/j.frl.2026.111140
- Found by: openalex (`doi:10.1016/j.frl.2026.111140`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper times the crypto market with the daily returns of 50 cross-sectional cryptocurrency anomaly portfolios. Building those portfolios needs a broad daily panel of individual coins with market caps and volumes, which the engine's fixed list of NYSE-traded ETFs and indices cannot supply, even approximately.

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
      `python -m pipeline review crypto-anomaly-timing-shahzad-2026 --match yes` (or `--match no --note "..."`)
