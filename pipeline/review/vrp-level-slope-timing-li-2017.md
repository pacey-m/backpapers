# Variance Risk Premium Level and Slope Forecast of the S&P 500 (`vrp-level-slope-timing-li-2017`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: The Variance Risk Premium: Components, Term Structures, and Stock Return Predictability (Junye Li, Gabriele Zinna, 2017). https://doi.org/10.1080/07350015.2016.1191502
- Found by: openalex (`doi:10.1080/07350015.2016.1191502`); text used: full text (https://figshare.com/articles/journal_contribution/The_Variance_Risk_Premium_Components_Term_Structures_and_Stock_Return_Predictability/3397591/2/files/5307898.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's tradable content is that the level and term slope of the variance risk premium help forecast S&P 500 excess returns, and a model-free version of both can be built from the VIX indices and SPY prices. The authors' parametric estimate and its jump/diffusion split cannot be rebuilt, and the text available is the abstract and Internet Appendix, so this is a loose test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Internet Appendix, note to Table A4); our own choice: Trading at month-end and holding one month
- Rule 2: found in the paper (Internet Appendix, note to Table A4); our own choice: BIL as the risk-free proxy; h = 1
- Rule 3: found in the paper (Internet Appendix, note to Table A4); our own choice: Trailing 21-session realised variance and VIX as the swap rate
- Rule 4: our own choice: Level = 1-month premium; slope = 6-month minus 1-month premium, with both premia built model-free from trailing realised variance and VIX indices
- Rule 5: found in the paper (Internet Appendix, note to Table A4); our own choice: Joint regression on level and slope, rolling window of available history and minimum of 24 observations
- Rule 6: our own choice: The whole trading rule: long or short SPY by the sign of the forecast

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules regress returns on a VRP level and a 6-month-minus-1-month slope; this text has no such regression. Its computable specification is univariate: R(t+h) on total (model-free) VRP alone. Drop the slope and VIX6M, unless the abstract, not reproduced here, explicitly prescribes level and slope. (the paper: "equity return forecasting regression estimates for the model-free measure")

## Notes from extraction to coding
Month-ends are the last session of each calendar month in the price window; the current date is the latest one. Use a month-end only if it has at least 126 daily log returns of SPY before it and valid ^VIX and ^VIX6M closes (forward-fill index gaps by a few sessions at most). A training pair (s, s+1) is completed when s+1 is on or before the current date, so the current month-end supplies the response of the last pair but is not itself a predictor row in training. Standardise with the training sample's mean and standard deviation; if a standard deviation is zero, hold nothing. Solve with numpy.linalg.lstsq. BIL, ^VIX and ^VIX6M weights are always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vrp-level-slope-timing-li-2017 --match yes` (or `--match no --note "..."`)
