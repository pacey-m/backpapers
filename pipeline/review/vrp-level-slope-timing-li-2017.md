# Variance Risk Premium Forecasts for Gold and Crude Oil (`vrp-level-slope-timing-li-2017`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: The Variance Risk Premium: Components, Term Structures, and Stock Return Predictability (Junye Li, Gabriele Zinna, 2017). https://doi.org/10.1080/07350015.2016.1191502
- Found by: openalex (`doi:10.1080/07350015.2016.1191502#variance-risk-premium-forecast-for-gold-and-crude-oil`); text used: full text (https://figshare.com/articles/journal_contribution/The_Variance_Risk_Premium_Components_Term_Structures_and_Stock_Return_Predictability/3397591/2/files/5307898.pdf), read in memory
- One of several strategies in this paper: Variance risk premium forecast for gold and crude oil: Monthly, forecast each of GLD's and USO's next-month excess return from its own model-free variance risk premium level (21-session realised variance minus squared ^GVZ or ^OVX), using a rolling regression. Go long or short each by the sign of the forecast; there is no term-slope predictor.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper never trades gold or oil, but it regresses next-month S&P 500 excess returns on a model-free variance risk premium, and that regression can be applied unchanged to GLD and USO using their CBOE volatility indices. Turning the forecast into positions is our choice, and this is a secondary specification in the paper, so confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Internet Appendix, Table A4 note); our own choice: Applying it to GLD with ^GVZ and USO with ^OVX; the paper studies only the S&P 500.
- Rule 2: found in the paper (Internet Appendix, Table A4 note); our own choice: The 21-session realised variance, the volatility-index implied variance and their difference as the construction.
- Rule 3: found in the paper (Internet Appendix, Table A4 note); our own choice: ^IRX as the risk-free rate, and applying this to gold and oil returns.
- Rule 4: found in the paper (Internet Appendix, Table A4 note); our own choice: One-month horizon, rolling window of past data and a 24-observation minimum.
- Rule 5: found in the paper (Internet Appendix, Table A4 note); our own choice: Using the fitted regression as a real-time forecast.
- Rule 6: our own choice: The whole rule: sign-based long or short positions of 50% per asset, held for one month.

## Notes from extraction to coding
Month-end = last session of each calendar month in the window; the current decision date is the latest month-end. Forward-fill ^GVZ, ^OVX and ^IRX over missing days. A month-end premium needs 21 valid daily returns (22 closes), so skip month-ends without them. The pair (premium at month-end t, excess return from t to t+1) is usable only if t+1 is on or before the decision date. The risk-free return for that pair uses ^IRX at t. If the premium has zero variance in the estimation sample, set the weight to 0. Each asset is handled independently, so one missing forecast leaves the other at 50%. No demeaning or standardising is needed, as it does not change the fitted forecast.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vrp-level-slope-timing-li-2017 --match yes` (or `--match no --note "..."`)
