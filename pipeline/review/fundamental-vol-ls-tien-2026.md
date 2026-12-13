# Fundamental Volatility Long-Short (`fundamental-vol-ls-tien-2026`)

- Outcome: **not_replicable** on 2026-12-13 (AI-generated, unverified)
- Paper: Fundamental Volatility (Hsianghung Tien, Tong Yao, Xiaoyan Zhang, 2026). https://doi.org/10.2139/ssrn.7753885
- Found by: ssrn (`doi:10.2139/ssrn.7753885`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The signal is the volatility of financial-statement variables (operating inputs such as costs, assets and employees), which needs quarterly or annual accounting data that free daily prices cannot supply. Using price volatility instead would be a different, already-known anomaly.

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
      `python -m pipeline review fundamental-vol-ls-tien-2026 --match yes` (or `--match no --note "..."`)
