# Post-Earnings-Announcement Drift on Standardized Earnings Surprises (`earnings-surprise-drift-foster-1984`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Earnings Releases, Anomalies, and the Behavior of Security Returns. (George J. Foster, Chris Olsen, Terry J. Shevlin, 1984). https://doi.org/10.2308/tar-4483133
- Found by: openalex (`doi:10.2308/tar-4483133`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is the surprise in reported quarterly earnings, timed from each announcement date, and daily prices cannot supply either. The abstract says surprise measures built from security returns show no drift, so a price-based proxy would not test the paper's finding.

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
      `python -m pipeline review earnings-surprise-drift-foster-1984 --match yes` (or `--match no --note "..."`)
