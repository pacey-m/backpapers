# Drift After Unexpected R&D Increases (`rd-increase-eberhart-2004`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: An Examination of Long‐Term Abnormal Stock Returns and Operating Performance Following R&D Increases (Allan C. Eberhart, William F. Maxwell, Akhtar R. Siddique, 2004). https://doi.org/10.1111/j.1540-6261.2004.00644.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2004.00644.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is an unexpected jump in a firm's R&D spending, which needs accounting data (R&D expense, sales and total assets) that no free daily price series can provide or approximate.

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
      `python -m pipeline review rd-increase-eberhart-2004 --match yes` (or `--match no --note "..."`)
