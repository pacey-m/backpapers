# Partial Functional Group LASSO Volatility Timing on the CSI 300 (`pfgl-csi300-vol-timing-hu-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: A Group‐Penalized Partial Functional Model for Market Volatility Forecasting (Xiaoxue Hu, Yang Li, Maozai Tian, 2026). https://doi.org/10.1002/for.70249
- Found by: openalex (`doi:10.1002/for.70249`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's volatility-timing strategy depends on a PFGL volatility forecast built from Chinese macroeconomic series and CSI 300 industry indicators. Free daily Yahoo prices cannot supply these. A forecast from prices alone would just be the existing volatility-managed strategy, not this paper's idea.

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
      `python -m pipeline review pfgl-csi300-vol-timing-hu-2026 --match yes` (or `--match no --note "..."`)
