# Bitcoin Timing with LASSO Forecasts from Ten Cryptocurrencies (`lasso-btc-altcoins-santos-2025`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Bitcoin and Main Altcoins: Causality and Trading Strategies (Silvia Edelweiss Crusco dos Santos, Hélder Sebastião, Nuno Miguel Barateiro Gonçalves Silva, 2025). https://doi.org/10.14195/2183-203x_59_1
- Found by: openalex (`doi:10.14195/2183-203x_59_1`); text used: full text (https://impactum-journals.uc.pt/notaseconomicas/article/download/16622/11141), read in memory, references and proofs removed (9,290 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a daily long-or-cash Bitcoin strategy driven by LASSO forecasts from returns, volumes, range volatility and illiquidity of ten coins, all computable from free daily crypto data. It is graded low because the engine trades one day after the signal and the paper describes the choice of the LASSO penalty ambiguously.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.9459, annual return: 0.564, annual vol: 0.5963
- Where: Table 6, column 'All' (LASSO on all ten cryptocurrencies, ±0.25% threshold, after 0.5% round-trip costs), out of sample from November 2019 to December 2022; annualised mean return, standard deviation and Sharpe ratio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and preliminary analysis)
- Rule 2: found in the paper (Section 4.2, strategy 'All')
- Rule 3: found in the paper (Section 4.2, Forecasting and Trading on Bitcoin)
- Rule 4: found in the paper (Section 4.2, LASSO estimator); our own choice: Unpenalised intercept is in the paper's constant term; standardisation of predictors is our choice.
- Rule 5: found in the paper (Section 4.2, choice of the regularisation parameter); our own choice: Train/validation split, re-fit on the full window and penalty grid.
- Rule 6: found in the paper (Section 4.2, trading rule)
- Rule 7: found in the paper (Section 4.2, trading rule)
- Rule 8: found in the paper (Section 4.2, trading rule); our own choice: Keeping the position inside the band and starting in cash follow from the paper's enter/exit description; the starting position is not stated.

## Notes from extraction to coding
History: a decision on day d needs prices and volumes from about d-721 (714 targets, 7 lags, 1 extra day for the differences). With data from 2017-11-09 the first decision falls around the start of November 2019. Do not decide before a full 714-row window exists.

Data gaps: if a close is missing, carry the previous close forward. If volume is zero or missing, carry the previous volume forward before taking logs and computing Amihud. Carry high and low forward the same way, or set the range to zero if they are missing. Drop no calendar days.

LASSO in numpy only: minimise (1/(2n))*||y - a - Xb||^2 + lambda*||b||_1. Standardise X and centre y on the rows used for each fit (707 rows for validation, 714 for the final fit), and apply the same transform to the validation and forecast rows. Give a constant column a zero coefficient. lambda_max = max|X'y|/n on the 707-row fit; use the same lambda value for the re-fit.

Speed: there is one fit per day over several years. Precompute the Gram matrix and solve all 50 penalties at once with a vectorised FISTA (B of shape 280x50), or use coordinate descent with warm starts and active sets. Use a fixed tolerance and iteration cap so results are deterministic. Step size is 1 / largest eigenvalue of X'X/n.

Ties in validation error: take the larger penalty. Return 'no change' when the forecast lies inside the band. The forecast is a log return compared directly with 0.0025. The trading-cost figures in the paper must not be added; the engine charges costs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lasso-btc-altcoins-santos-2025 --match yes` (or `--match no --note "..."`)
