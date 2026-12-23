# G10 Dollar 3-Month Basket Momentum (`g10-dollar-trend-3m-bruno-2019`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Currency Depreciation and Emerging Market Corporate Distress (Valentina Giulia Bruno, Hyun Song Shin, 2019). https://doi.org/10.1287/mnsc.2018.3280
- Found by: openalex (`doi:10.1287/mnsc.2018.3280#g10-dollar-momentum`); text used: abstract only (no open full text)
- One of several strategies in this paper: G10 dollar momentum: Monthly on G10 pairs (EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CAD, USD_CHF): long the dollar against all if the equal-weight basket's 3-month dollar return is positive, short it otherwise.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract links EM firm vulnerability to dollar strength, and the assigned variant is a time-series trend rule on a G10 dollar basket. It uses only free G10 FX pairs and differs from the main EM-versus-US entry in signal, instruments and horizon.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 63 weekday observations of the pair price series. The first decision needs at least 64 prices. Weights are fractions of NAV, each +/-1/7, so gross exposure is 1. Month-end is the last session of the month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review g10-dollar-trend-3m-bruno-2019 --match yes` (or `--match no --note "..."`)
