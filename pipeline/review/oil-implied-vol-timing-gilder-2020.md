# Crude Oil Volatility Timing with Option-Implied Volatility (`oil-implied-vol-timing-gilder-2020`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Volatility Forecasts Embedded in the Prices of Crude-Oil Options (Dudley Gilder, Leonidas Tsiaras, 2020). https://doi.org/10.2139/ssrn.3590281
- Found by: openalex (`doi:10.2139/ssrn.3590281`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/fut.22114)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract reports volatility-timing gains from implied-volatility forecasts of crude oil. The paper's best measure needs option prices, but the free CBOE oil volatility index (^OVX) gives an implied-volatility signal, so a loose version of crude-oil volatility timing can be tested.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align ^OVX to the USO sessions and forward-fill. Drop any t where OVX or the 21 forward returns are missing, or IV2 is not positive, then take the last 504 valid observations. There must be no look-ahead: the last t used is 21 sessions before the decision date. If today's sigma is not finite or not positive, hold no position. Return weights for USO only, or 0 for ^OVX.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review oil-implied-vol-timing-gilder-2020 --match yes` (or `--match no --note "..."`)
