# Earnings Seasonality Spread Around Management Earnings Forecasts (China A-shares) (`earnings-seasonality-mef-jiang-2022`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Earnings Seasonality, Management Earnings Forecasts, and Stock Returns (Danling Jiang, Pan Song, Hongquan Zhu, 2022). https://doi.org/10.1016/j.cjar.2023.100303
- Found by: openalex (`doi:10.1016/j.cjar.2023.100303`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal ranks firms by historical quarterly earnings seasonality and conditions on management earnings forecast dates in Chinese A-shares. That needs accounting data and announcement dates, which free daily prices cannot supply, even approximately.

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
      `python -m pipeline review earnings-seasonality-mef-jiang-2022 --match yes` (or `--match no --note "..."`)
