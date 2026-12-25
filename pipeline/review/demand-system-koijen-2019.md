# Demand-System Expected Returns from Institutional Holdings (`demand-system-koijen-2019`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: A Demand System Approach to Asset Pricing (Ralph S. J. Koijen, Motohiro Yogo, 2019). https://doi.org/10.1086/701683
- Found by: openalex (`doi:10.1086/701683`); text used: abstract only (open-access PDF: GET http://researchdatabase.minneapolisfed.org/downloads/wm117p16m failed: <urlopen error timed out>)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The only tradable idea here, cross-sectional return predictability implied by the estimated demand system, depends on institutional holdings and firm accounting characteristics. Free daily prices cannot stand in for these, and a price-only rule would test a different idea.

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
      `python -m pipeline review demand-system-koijen-2019 --match yes` (or `--match no --note "..."`)
