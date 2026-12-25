# Stock Market Timing with the Bond Forward-Rate Factor (`forward-factor-stocks-cochrane-2005`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Bond Risk Premia (John H. Cochrane, Monika Piazzesi, 2005). https://doi.org/10.1257/0002828053828581
- Found by: openalex (`doi:10.1257/0002828053828581#forward-rate-factor-timing-of-stocks`); text used: abstract only (open-access PDF: HTTP 403 for https://www.nber.org/papers/w9178.pdf)
- One of several strategies in this paper: Forward-rate factor timing of stocks: The paper finds that the bond return-forecasting factor also predicts stock returns. Using the same monthly forward-rate signal from ^IRX, ^FVX and ^TNX, go long SPY when the smoothed tent factor is above its trailing two-year mean and short SPY when it is below.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The forward-rate factor can be approximated from the free Yahoo Treasury yield indices and used to time SPY long or short. It trades a different asset (stocks) from the bond-timing main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Resample each yield series to month-end by taking the last non-NaN value within the month (yield indices can be missing on some NYSE sessions); include the current decision date as the current month-end. Solve the quadratic with a 3x3 linear system (numpy.linalg.solve). Yields may be near zero or slightly negative (2020-2021), which needs no special handling. A month with any of the three yields missing entirely gives no x; require 26 valid consecutive monthly values, otherwise SPY = 0. The signal tickers must be in the universe with weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review forward-factor-stocks-cochrane-2005 --match yes` (or `--match no --note "..."`)
