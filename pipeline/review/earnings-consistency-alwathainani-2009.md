# Consistency of Past Earnings Growth (`earnings-consistency-alwathainani-2009`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Consistency of firms' past financial performance measures and future returns (Abdulaziz M. Alwathainani, 2009). https://doi.org/10.1016/j.bar.2009.08.001
- Found by: openalex (`doi:10.1016/j.bar.2009.08.001`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is built from several years of firms' accounting results (earnings per share and related performance measures), which daily price series cannot provide or reasonably approximate. A price-only substitute would test a different idea.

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
      `python -m pipeline review earnings-consistency-alwathainani-2009 --match yes` (or `--match no --note "..."`)
