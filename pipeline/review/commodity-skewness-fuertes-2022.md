# Commodity Futures Realized Skewness Long-Short (`commodity-skewness-fuertes-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Risk‐neutral skewness and commodity futures pricing (Ana-María Fuertes, Zhenya Liu, Weiqing Tang, 2022). https://doi.org/10.1002/fut.22308
- Found by: openalex (`doi:10.1002/fut.22308`); text used: full text (https://openaccess.city.ac.uk/id/eprint/27562/1/Risk_Neutral_Skewness_and_Commodity_Futures_Pricing.pdf), read in memory, references and proofs removed (10,030 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The headline strategy sorts commodities on option-implied skewness, which needs options data we do not have. The paper also forms and reports a long-short portfolio on realized (Pearson) skewness, which can be built from daily futures returns on most of the same markets.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0163, annual vol: None
- Where: Section 5.1 text discussing Table 3: annualised return of the Pearson-skewness sorted long-short portfolio (SK), weekly rebalancing, 2007-2016. No Sharpe ratio for SK is readable in the text.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, Data); our own choice: Dropping the three markets that are not available and using the engine's front-contract series.
- Rule 2: found in the paper (Section 4.1, Data); our own choice: Moving to the next session when Tuesday is a holiday; execution at the following close.
- Rule 3: found in the paper (Section 4.1, Data)
- Rule 4: found in the paper (Section 4.2.2, Commodity Market Variables (eq. 7)); our own choice: Leaving out markets with fewer than 252 returns.
- Rule 5: found in the paper (Section 4.2.3, Risk Factor Portfolio Construction); our own choice: Rounding the quartile size down to a whole number of markets.
- Rule 6: found in the paper (Section 5.1, Summary Statistics); our own choice: Reading full collateralisation as 50% long and 50% short, with equal weights within each leg.

## Notes from extraction to coding
Rebalance is D so that the decision can fall on Tuesdays. Act when the current date's weekday is Tuesday or later (weekday >= 1) and no earlier session of the same ISO week had weekday >= 1. Otherwise return 'no change'. The first decision is the first qualifying date in the backtest. Take each market's last 252 non-missing daily log returns and require a valid price on the decision date (if a market has none, leave it out that week). Compute s with ddof=1 and the third central moment with divisor 252. Break ties in SK by ticker order. Do not use price levels, since the series are back-adjusted.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-skewness-fuertes-2022 --match yes` (or `--match no --note "..."`)
