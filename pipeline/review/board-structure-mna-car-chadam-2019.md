# Board Structure and Acquirer Announcement Returns (`board-structure-mna-car-chadam-2019`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Does the structure of the board of directors improve M&A performance? (Aleksandra Anna Chadam, 2019). https://doi.org/10.17951/ijsr.2018.7.0.15-31
- Found by: openalex (`doi:10.17951/ijsr.2018.7.0.15-31`); text used: open-access PDF (https://journals.umcs.pl/ijsr/article/download/8228/6176), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a cross-sectional event-study regression of acquirer announcement returns on board characteristics (independence, classification, size, CEO duality, gender diversity). It describes no trading rule, and its signals need ISS board data, Thomson One deal data and Compustat fundamentals, which no free daily price series can provide.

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
      `python -m pipeline review board-structure-mna-car-chadam-2019 --match yes` (or `--match no --note "..."`)
