# Volatility and Correlation Timing Mean-Variance Allocation with Commodity Futures (`vol-corr-timing-commodities-pouliasis-2018`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Volatility and correlation timing: The role of commodities (Panos K. Pouliasis, Nikos C. Papapostolou, 2018). https://doi.org/10.1002/fut.21939
- Found by: openalex (`doi:10.1002/fut.21939`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/19758/1/Pouliasis%20Papapostolou%20Volatility%20and%20Correlation%20Timing.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core strategy is a dynamic mean-variance allocation across S&P 500, Treasury bond and commodity futures, driven by forecasts of volatility and correlation. The engine has futures for all of these, so a simplified version (EWMA covariance in place of GARCH/DCC) can be tested.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.778, annual return: None, annual vol: None
- Where: Table 5, Panel B (stock, bond, cash and GSCI), Maximum Return (12% target vol), CCC model, weekly rebalancing, out-of-sample 2005-2012, before transaction costs. The paper's own portfolio uses the GSCI index rather than the gold and oil futures used here.

## Notes from extraction to coding
Use pandas ewm-style recursion with lambda 0.97 on demeaned returns, or the plain weighted sum of outer products with weights proportional to lambda^age. Use np.linalg.solve; fall back to zero weights if the matrix is singular. Drop rows with NaN returns. Return weights for all four tickers every week.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vol-corr-timing-commodities-pouliasis-2018 --match yes` (or `--match no --note "..."`)
