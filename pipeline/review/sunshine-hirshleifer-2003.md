# Morning Sunshine and Daily Stock Index Returns (`sunshine-hirshleifer-2003`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Good Day Sunshine: Stock Returns and the Weather (David A. Hirshleifer, Tyler Shumway, 2003). https://doi.org/10.1111/1540-6261.00556
- Found by: openalex (`doi:10.2139/ssrn.265674`); text used: abstract only (open-access PDF: HTTP 403 for https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=10180&context=facpub)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The whole signal is morning cloud cover in the city of each country's stock exchange. No Yahoo, futures or currency price series carries weather observations, and prices cannot stand in for them.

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
      `python -m pipeline review sunshine-hirshleifer-2003 --match yes` (or `--match no --note "..."`)
