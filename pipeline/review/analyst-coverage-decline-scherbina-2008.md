# Decline in Analyst Coverage (`analyst-coverage-decline-scherbina-2008`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Analyst Disagreement, Forecast Bias and Stock Returns (Anna D. Scherbina, 2008). https://doi.org/10.2139/ssrn.894381
- Found by: openalex (`doi:10.2139/ssrn.894381`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal comes from analyst data (changes in how many analysts forecast a firm's earnings, and how much their forecasts disagree), which no free daily price series can provide or reasonably proxy.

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
      `python -m pipeline review analyst-coverage-decline-scherbina-2008 --match yes` (or `--match no --note "..."`)
