# ESG Rating Premium: Backfilled versus Real-Time Scores (`esg-hindsight-liu-2026`)

- Outcome: **not_replicable** on 2026-12-27 (AI-generated, unverified)
- Paper: Hindsight in ESG Ratings: Backfilled versus Real-Time Scores and the Cross-Section of Stock Returns (Wenchien Liu, Wenrang Liu, 2026). https://doi.org/10.5281/zenodo.25636340
- Found by: openalex (`doi:10.5281/zenodo.25636340`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy sorts stocks on firm-level ESG ratings, both backfilled and as published in real time. No free daily price series provides or approximates these.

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
      `python -m pipeline review esg-hindsight-liu-2026 --match yes` (or `--match no --note "..."`)
