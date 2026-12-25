# Analysts' Earnings Forecast to Price (`forecast-to-price-elgers-2001`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Delayed Security Price Adjustments to Financial Analysts' Forecasts of Annual Earnings (Pieter T. Elgers, May H. Lo, Ray J. Pfeiffer, 2001). https://doi.org/10.2308/accr.2001.76.4.613
- Found by: openalex (`doi:10.2308/accr.2001.76.4.613`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is analysts' forecast of annual earnings divided by share price, which needs a history of analyst forecasts. No free daily price series can provide or approximate it.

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
      `python -m pipeline review forecast-to-price-elgers-2001 --match yes` (or `--match no --note "..."`)
