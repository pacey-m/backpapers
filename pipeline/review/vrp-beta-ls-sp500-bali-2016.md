# Long-Short on Stock Covariance with the Variance Risk Premium (`vrp-beta-ls-sp500-bali-2016`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Risk, Uncertainty, and Expected Returns (Turan G. Bali, Hao Zhou, 2017). https://doi.org/10.1017/s0022109016000417
- Found by: openalex (`doi:10.1017/s0022109016000417`); text used: full text (https://www.federalreserve.gov/pubs/feds/2011/201145/201145pap.pdf), read in memory, references and proofs removed (10,937 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's signal, each stock's DCC conditional covariance with the variance risk premium, can be built from daily closes of S&P 500 stocks, ^VIX and ^GSPC. The authors estimate it on monthly data from 1990, so it has to be estimated on daily data within the engine's window.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.08, annual vol: None
- Where: Journal abstract: annualised 8% premium of equity portfolios highly correlated with the VRP over those minimally correlated. It is an asset-pricing premium on portfolios, not the net return of a traded S&P 500 decile strategy. No Sharpe ratio is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 7.4, Results from Individual Stocks); our own choice: Monthly point-in-time membership and the 252-return minimum
- Rule 2: found in the paper (Section 4.1, Variance Risk Premia)
- Rule 3: found in the paper (Section 4.1, Variance Risk Premia); our own choice: Daily close-to-close returns over 21 sessions instead of five-minute returns
- Rule 4: found in the paper (Section 2.1, Definition and Measurement); our own choice: Overlapping daily observations within the window
- Rule 5: found in the paper (Section 4.1, Variance Risk Premia); our own choice: Daily VRP series
- Rule 6: found in the paper (Section 5.1, footnote 14); our own choice: Daily raw returns instead of monthly excess returns
- Rule 7: found in the paper (Section 5, Estimation Methodology, step 1); our own choice: Daily data, variance targeting and grid search
- Rule 8: found in the paper (Section 5.1, Estimating Time-Varying Conditional Covariances); our own choice: Daily data and grid search
- Rule 9: found in the paper (Section 6.1, Ten Decile Portfolios); our own choice: Decile long-short, equal weights, 100% per side, monthly holding

## Notes from extraction to coding
Sessions: align ^VIX and ^GSPC on the NYSE calendar and forward-fill an isolated missing VIX value. VRP exists from the 21st session of the window's index data.

Stock data starts in 2016. Use each stock's available returns over the sessions it shares with the VRP series. Require a valid price at t and at least 252 returns. Treat isolated gaps as a zero residual, or skip the update for that day.

GARCH with variance targeting: b0 = s2 * (1 - b1 - b2), where s2 is the sample variance of the residuals. Start the recursion at s2. Grid: b1 in {0.02, 0.04, 0.06, 0.09, 0.12, 0.18, 0.25}, b2 in {0.50, 0.65, 0.75, 0.82, 0.87, 0.90, 0.93, 0.96}, keeping b1 + b2 < 0.999. Minimize sum(log h + e^2 / h).

DCC grid: a1 in {0, 0.005, 0.01, 0.02, 0.035, 0.06, 0.10}, a2 in {0, 0.5, 0.8, 0.9, 0.94, 0.97, 0.99}, keeping a1 + a2 < 0.999. Start q_iv at rbar and q_ii, q_vv at 1. Minimize sum(log(1 - r^2) + (u1^2 + u2^2 - 2*r*u1*u2) / (1 - r^2) - u1^2 - u2^2), with |r| clipped below 0.999.

Vectorize over grid points and stocks, looping only over time, so each month-end runs quickly. Break grid ties by the first grid point so the result is deterministic.

The last recursion step, which uses the residuals at t, gives the t+1 forecast. The VRP forecast standard deviation is common to all stocks, but keep it in the product so the sign and value are as defined.

Decile size is floor(N/10). Break ranking ties by ticker name. If the VRP regression cannot be fitted or fewer than 50 stocks are eligible, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vrp-beta-ls-sp500-bali-2016 --match yes` (or `--match no --note "..."`)
