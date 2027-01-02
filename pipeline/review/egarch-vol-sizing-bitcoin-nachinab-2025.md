# Bitcoin Position Sizing with an EGARCH Volatility Forecast (`egarch-vol-sizing-bitcoin-nachinab-2025`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: An Exploration of The Volatility Clustering Present in Bitcoin’s Price Data, Comparing The GARCH, EGARCH And GJR-GARCH Models. (Ebenezer Bizor Nachinab, Alfred Asiwome Adu, Amofa Augustine, Enoch Deyaka Mwini, Michael Adu-Obuobi, Kenneth Saka Agyapong, 2025). https://doi.org/10.51583/ijltemas.2025.1411000037
- Found by: openalex (`doi:10.51583/ijltemas.2025.1411000037`); text used: full text (https://www.ijltemas.in/submission/online/article/view/3574/4446), read in memory, references and proofs removed (7,684 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper backtests Bitcoin position sizing driven by its EGARCH(3,2) volatility forecast and reports the results, and the forecast can be rebuilt from daily BTC-USD closes. It never gives the sizing formula, target or cap, so this is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.74, annual return: 0.3124, annual vol: 0.4231
- Where: Table 9, column 'Volatility-Based Position Sizing' (EGARCH(3,2) forecasts), period 2017-2023, pp. 436-437. The paper does not say whether costs are deducted.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Research Methodology); our own choice: Long only, daily decisions, execution at the next close, idle capital in cash
- Rule 2: found in the paper (Data Analysis Results, after Table 1); our own choice: Expanding window starting 2015-01-01
- Rule 3: found in the paper (Data Analysis Results, after Table 1)
- Rule 4: found in the paper (GARCH-Family Model Specifications and Table 2); our own choice: Reading of the (3,2) order
- Rule 5: found in the paper (Empirical Analysis and Model Diagnostics, before Table 2); our own choice: Gaussian likelihood, stationarity and invertibility limits, yearly re-estimation on an expanding window
- Rule 6: found in the paper (Forecast of Bitcoin’s percentage volatility); our own choice: One-day horizon, division by the latest close and annualisation with 365
- Rule 7: found in the paper (Trading Strategy Performance, discussion of Table 9); our own choice: Inverse-volatility formula, 40% annual target, cap of 1 and daily reset

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules estimate ARMA(3,3) first, then fit EGARCH to its residuals. The paper fits ARIMA(3,1,3) and EGARCH(3,2) as one combined model; Table 3's mean coefficients differ by variance model. Neither data nor engine forces two steps. Estimate mean and variance parameters jointly by maximum likelihood. (the paper: "this was done by optimizing a combination of ARIMA (3,1,3)")

## Notes from extraction to coding
Implement with numpy, pandas and math only, and make it deterministic.
- Fitting sample: all x(t) up to 31 December of the year before the decision date. The first fit for 2018 uses 2015-2017. Cache parameters by fitting year. Each year's fit must depend only on its own fitting sample (no warm start from another year's solution), so results do not depend on the order of calls.
- Before fitting, divide x by the standard deviation of x over the fitting sample, and use the same scale for filtering that year. Convert the forecast standard deviation back to dollars by multiplying by the scale.
- Joint maximum likelihood over 16 parameters: mu, phi1-3, theta1-3, w, a1-3, g1-3, b1-2. One recursion computes e(t) from the mean equation and s2(t) from the variance equation together, and the likelihood is -0.5 * sum(ln s2 + e^2 / s2).
- Set the initial residuals and pre-sample shock terms to 0 and the initial ln s2 to the log sample variance of x in the fitting sample. Clip ln s2 to a safe range (for example -20 to 20).
- Starting values (initialisation only, all 16 are then optimised together): mu, phi and theta from a Hannan-Rissanen fit (long AR of about 20 lags for proxy residuals, then OLS on 3 lags of x and 3 lagged residuals); b1 = 0.9, b2 = 0.05, g1 = 0.2, other a and g = 0, w = (1 - b1 - b2) times the log variance of the residuals. If a starting AR or MA polynomial has a root of modulus 0.98 or more, reflect or shrink it inside.
- Limits: return a large penalty if any AR root has modulus of 0.999 or more, any MA root 0.99 or more, |b1 + b2| >= 1, or the value is not finite.
- Optimiser: BFGS in numpy with finite-difference gradients, backtracking line search and a fixed iteration limit (Nelder-Mead converges poorly in 16 dimensions). To keep run time down, the recursion can be evaluated for all perturbed parameter vectors at once (a loop over time, vectorised over parameter sets), or written with plain Python floats.
- AR and MA roots may nearly cancel, which makes the likelihood flat in places; stop at the iteration limit and use the best point found.
- The forecast for t+1 uses the shocks through t. If the fit or forecast is not finite, return no change.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review egarch-vol-sizing-bitcoin-nachinab-2025 --match yes` (or `--match no --note "..."`)
