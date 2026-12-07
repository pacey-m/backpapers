# Phantom Diversification Overlay (Tested vs Calm-Only Breadth) (`phantom-breadth-overlay-basaure-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Phantom Diversification: Tested Breadth and Hidden Fragility in Calm Markets (Tomas Basaure Larrain, 2026). https://doi.org/10.3905/jpm.2026.097
- Found by: openalex (`doi:10.3905/jpm.2026.097`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a tradable overlay: estimate stress-tested versus calm-only diversification breadth from ETF return correlations, then cut risk when apparent breadth is mostly 'phantom' in calm markets. Everything it needs can be computed from daily ETF prices. Only the abstract is available, so the breadth measure, thresholds and allocation are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use numpy.linalg.eigvalsh on correlation matrices. Drop rows with NaN across the 12 ETFs before computing returns-based statistics. If fewer than 30 stress days or fewer than 300 return days are available, return the base equal-weight portfolio (no overlay). For the earlier month-end PS values, use month-end dates inside the window that have at least 63 prior returns; if fewer than 12 such values exist, treat the phantom signal as false. Rolling vol medians and stress percentiles use only data up to the decision date. The month-end raw breadth for past dates uses the 63 returns ending on that past month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review phantom-breadth-overlay-basaure-2026 --match yes` (or `--match no --note "..."`)
