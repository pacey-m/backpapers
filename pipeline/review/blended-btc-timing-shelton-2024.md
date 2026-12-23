# Blended Univariate Prediction Timing of Bitcoin vs Cash (`blended-btc-timing-shelton-2024`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Bitcoin Return Prediction: Is It Possible via Stock-to-Flow, Metcalfe’s Law, Technical Analysis, or Market Sentiment? (Austin Shelton, 2024). https://doi.org/10.3390/jrfm17100443
- Found by: openalex (`doi:10.3390/jrfm17100443`); text used: open-access PDF (https://www.mdpi.com/1911-8074/17/10/443/pdf?version=1727746338), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's blended-prediction Bitcoin/cash timing strategy can be approximated from BTC-USD daily prices alone, using its price-based predictors. The on-chain, stock-to-flow and sentiment predictors are unavailable, and the 24-month burn-in and expanding history don't fit the 700-session window, so this is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.1, annual return: 0.5075, annual vol: 0.4372
- Where: Table 5, base case (50% steady-state BTC allocation, leverage 1), June 2018-Feb 2024, net of 40 bp costs; this uses the paper's full predictor set, including on-chain and sentiment variables.

## Notes from extraction to coding
Use numpy OLS (np.polyfit or closed form). Compute predictors with rolling means over the whole window, then drop NaN rows. Training rows must satisfy s+30 <= t. The blended prediction series is computed over the last 365 days using the single fit at t. Percentile rank = fraction of the 365 values <= today's. Return 0 weight if too little history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review blended-btc-timing-shelton-2024 --match yes` (or `--match no --note "..."`)
