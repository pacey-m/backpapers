# Market Timing with Recursively Selected Forecasting Regressions (`recursive-timing-pesaran-1995`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Predictability of Stock Returns: Robustness and Economic Significance (M. Hashem Pesaran, Allan Timmermann, 1995). https://doi.org/10.1111/j.1540-6261.1995.tb04055.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1995.tb04055.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core idea, monthly market timing from forecasting regressions that are re-selected and re-estimated in real time, can be tested with index prices, a price-derived dividend yield and Treasury yield tickers. The paper's macroeconomic predictors and long estimation history are not available, so this is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Month-end rows: group the history by calendar month and take the last row of each; the current decision date is the month-end t.
- Forward-fill ^IRX, ^TNX, ^GSPC and ^SP500TR over missing days before computing.
- DY needs 63 earlier sessions, so skip month-ends without them. B_{s-1} and L_{s-1} need the previous month-end.
- Use np.linalg.lstsq. Standardising the predictors with the estimation-sample mean and standard deviation (and applying the same to the values at t) is fine and does not change the forecast. Skip a predictor with zero variance in the sample, which can happen when rates are flat.
- Iterate over subsets in order of size so that ties go to the smaller model. The intercept-only model has adjusted R-squared 0.
- Require n - k - 1 > 0.
- ^IRX can be near zero or slightly negative; use it as is.
- Return weights for every ticker, with 0 for the index tickers.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review recursive-timing-pesaran-1995 --match yes` (or `--match no --note "..."`)
