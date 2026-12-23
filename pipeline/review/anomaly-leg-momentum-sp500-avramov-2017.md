# Anomaly Leg Momentum on S&P 500 Stocks (`anomaly-leg-momentum-sp500-avramov-2017`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Scaling up Market Anomalies (Doron Avramov, Si Cheng, Amnon Schreiber, Jacob Shemer, 2017). https://doi.org/10.3905/joi.2017.26.3.089
- Found by: openalex (`doi:10.3905/joi.2017.26.3.089`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes momentum in anomaly long and short legs, selected by their past one-month return, and this can be approximated with price-only anomaly portfolios built from S&P 500 members.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The window has about 500 sessions at most, and 252+21 sessions of lookback are needed for the leg-return computation, so this is fine. Drop stocks with NaNs in the required windows. For the previous formation date, truncate the price window by 21 rows and compute the scores there. Leg return = mean of the stocks' simple returns from the row 21 sessions back to the last row. If fewer than 20 stocks are scorable, return no positions (all zero).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review anomaly-leg-momentum-sp500-avramov-2017 --match yes` (or `--match no --note "..."`)
