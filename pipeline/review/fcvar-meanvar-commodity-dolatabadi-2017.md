# Mean-Variance Commodity Futures Timing from Basis-Based Return Forecasts (`fcvar-meanvar-commodity-dolatabadi-2017`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Economic significance of commodity return forecasts from the fractionally cointegrated VAR model (Sepideh Dolatabadi, Paresh Kumar Narayan, Morten Ørregaard Nielsen, Ke Xu, 2017). https://doi.org/10.1002/fut.21866
- Found by: openalex (`doi:10.1002/fut.21866`); text used: open-access PDF (https://pure.au.dk/ws/files/166872388/Nielsen_2018_Economic_significance_of_commodity_return_forecasts.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's trading rule is a daily mean-variance position on each commodity futures market, sized from a one-day return forecast. The FCVAR model needs spot prices, which are unavailable, so it is approximated by a rolling regression on lagged return and roll yield (low confidence).

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 7 gives per-commodity futures Sharpe ratios (average 0.748 for FCVAR, daily rebalancing, gamma=6, weights in [-0.5,1.5]); the closest single figure is not a portfolio, so none is reported.

## Notes from extraction to coding
If roll-yield history is not available in the 700-session window, build the history proxy from log(ES2-type second contract) minus log(front) where prices allow; if that fails, fit the regression on lagged returns only and use roll yield only as the current-day regressor with the coefficient fixed at zero. Skip a market on a day when it has too little data (weight 0). Clip mu/sigma2 to avoid division blow-ups.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fcvar-meanvar-commodity-dolatabadi-2017 --match yes` (or `--match no --note "..."`)
