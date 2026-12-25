# Debt Capacity (Asset Tangibility) among Financially Constrained Firms (`debt-capacity-hahn-2009`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Financial Constraints, Debt Capacity, and the Cross‐section of Stock Returns (Jaehoon Hahn, Hangyong Lee, 2009). https://doi.org/10.1111/j.1540-6261.2009.01452.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2009.01452.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is asset tangibility (debt capacity) within financially constrained manufacturing firms, which requires balance-sheet and firm-classification data. Daily prices cannot supply or reasonably approximate it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review debt-capacity-hahn-2009 --match yes` (or `--match no --note "..."`)
