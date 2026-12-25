# Drift after Analyst Forecast Revisions under Information Uncertainty (`forecast-revision-drift-hou-2014`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Investors’ Reactions to Analysts’ Forecast Revisions and Information Uncertainty: Evidence of Stock Price Drift (Tony Chieh‐Tse Hou, Weifeng Hung, Simon S. Gao, 2014). https://doi.org/10.1177/0148558x14530129
- Found by: openalex (`doi:10.1177/0148558x14530129`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The trading signal is the direction of analysts' earnings forecast revisions on Australian stocks. Free daily price data cannot provide analyst forecasts, even approximately.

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
      `python -m pipeline review forecast-revision-drift-hou-2014 --match yes` (or `--match no --note "..."`)
