# HEAVY-Style Volatility Forecast Regime Timing on SPY (`heavy-vol-regime-timing-shephard-2010`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Realising the future: forecasting with high‐frequency‐based volatility (HEAVY) models (Neil Shephard, Kevin Keith Sheppard, 2010). https://doi.org/10.1002/jae.1158
- Found by: openalex (`doi:10.1002/jae.1158`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/jae.1158)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. The HEAVY model is a daily volatility forecasting model built on realised measures from intraday data, so I implemented a tradable volatility-regime timing rule. It uses a HEAVY-style recursion on squared daily returns, because the engine has no realised measures for the daily rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log returns of SPY over the provided window. Compute L as the mean of squared returns over the window. Initialise h = L. Update h = (1-a-b)*L + a*r^2 + b*h for each day in order; the last value is the forecast for the next day. Compare it with the median of the last 252 values of h. If fewer than 252 forecasts exist, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review heavy-vol-regime-timing-shephard-2010 --match yes` (or `--match no --note "..."`)
