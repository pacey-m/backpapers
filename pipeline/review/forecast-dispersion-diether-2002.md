# Analyst Forecast Dispersion in the Cross Section of Stocks (`forecast-dispersion-diether-2002`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Differences of Opinion and the Cross Section of Stock Returns (Karl B. Diether, Christopher J. Malloy, Anna D. Scherbina, 2002). https://doi.org/10.1111/0022-1082.00490
- Found by: openalex (`doi:10.1111/0022-1082.00490`); text used: abstract only (open-access PDF: HTTP 403 for https://scholarsarchive.byu.edu/context/facpub/article/10100/viewcontent/5_DifferencesOpinion.pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy sorts stocks on the dispersion of analysts' earnings forecasts, which requires analyst forecast data such as I/B/E/S. Daily prices cannot supply this signal, even approximately.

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
      `python -m pipeline review forecast-dispersion-diether-2002 --match yes` (or `--match no --note "..."`)
