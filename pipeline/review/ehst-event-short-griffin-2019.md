# Extreme Heat Event Reaction in Local Equities (`ehst-event-short-griffin-2019`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Extreme high surface temperature events and equity-related physical climate risk (Paul A. Griffin, David H. Lont, Martien Jan Peter Lubberink, 2019). https://doi.org/10.1016/j.wace.2019.100220
- Found by: openalex (`doi:10.1016/j.wace.2019.100220`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S2212094719300817/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is an extreme-heat event matched by county to firm headquarters, which needs daily county temperature records and headquarter locations. No free daily price series carries either. The paper is also an event study of returns, not a defined trading rule.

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
      `python -m pipeline review ehst-event-short-griffin-2019 --match yes` (or `--match no --note "..."`)
