# Treasury Return Forecasts from Yield Spreads and a Real-Time Macro Factor (`bond-revision-predictability-ghysels-2018`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: Forecasting through the Rearview Mirror: Data Revisions and Bond Return Predictability (Éric Ghysels, Casidhe Horan Troyer, Emanuel Moench, 2018). https://doi.org/10.1093/rfs/hhx098
- Found by: openalex (`doi:10.1093/rfs/hhx098`); text used: full text (https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr581.pdf), read in memory, references and proofs removed (7,115 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The forecasts depend on a factor built from first-release (vintage) values of 68 US macroeconomic series, which daily market prices cannot supply. This description is based on the full New York Fed staff report version (no. 581, revised March 2014), which may differ from the journal article.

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
      `python -m pipeline review bond-revision-predictability-ghysels-2018 --match yes` (or `--match no --note "..."`)
