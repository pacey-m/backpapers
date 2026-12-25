# Accruals Combined with Analyst Forecast Revisions (`accrual-revisions-barth-2004`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Analyst Earnings Forecast Revisions and the Pricing of Accruals (Mary E. Barth, Amy P. Hutton, 2004). https://doi.org/10.1023/b:rast.0000013629.59222.df
- Found by: openalex (`doi:10.1023/b:rast.0000013629.59222.df`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy combines accounting accruals with revisions to analysts' earnings forecasts. Neither can be derived, even approximately, from daily price data.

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
      `python -m pipeline review accrual-revisions-barth-2004 --match yes` (or `--match no --note "..."`)
