# Changepoint-Filter Timing of the Size Spread (`adaptive-memory-value-timing-alonso-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: When Does a Changepoint Filter Improve Factor Forecasts? (Miquel Noguer Alonso, 2026). https://doi.org/10.5281/zenodo.24958420
- Found by: openalex (`doi:10.5281/zenodo.24958420#changepoint-filter-timing-of-the-size-spread`); text used: full text (https://zenodo.org/records/24958421/files/Changepoint_Filters_24958421_Rev.pdf), read in memory, references and proofs removed (932 characters)
- One of several strategies in this paper: Changepoint-filter timing of the size spread: Apply the same monthly filter and exposure rule to a small-minus-large spread (long IWM, short IWB). The paper forecasts the SMB factor with these settings but does not report trading it.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper applies its changepoint filter, with the same prior and hazard, to the US size factor (SMB) and defines a monthly exposure rule, which it reports trading only on the value factor. Applying that rule unchanged to SMB can be tested with a small-cap minus large-cap ETF spread.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5); our own choice: IWM minus IWB as the SMB proxy; applying the trading rule to SMB
- Rule 2: found in the paper (Section 4); our own choice: month-end adjusted closes and the limited history window
- Rule 3: found in the paper (Section 4)
- Rule 4: found in the paper (Section 1)
- Rule 5: found in the paper (Section 1)
- Rule 6: found in the paper (Section 2)
- Rule 7: found in the paper (Section 4)
- Rule 8: found in the paper (Section 2)
- Rule 9: found in the paper (Section 4); our own choice: starting exposure of zero and rebuilding the path from the available window
- Rule 10: our own choice: equal dollar long and short ETF legs with idle cash

## Notes from extraction to coding
Month-end price = last available close of each calendar month. The first return needs two month-end closes, so drop any partial first month with no prior month-end. Compute the Student t log density with math.lgamma and normalise the weights in log space. The t scale is sqrt(b*(1+1/K)/a). The predictive component for age r uses the r most recent observations before the one being predicted. The array of ages grows by one each month, with no pruning or cap. A single forward pass over the observations gives the whole exposure path: after updating with y_t, compute the forecast, then update f, starting from f = 0 before the forecast that follows y_1. The c = 0.001 is only the band parameter of the decision rule; the engine charges actual trading costs separately. Return weights {IWM: f, IWB: -f}, so gross exposure is at most 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review adaptive-memory-value-timing-alonso-2026 --match yes` (or `--match no --note "..."`)
