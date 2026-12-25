# Same-Calendar-Month Seasonality in Stock Returns (`same-month-seasonality-heston-2008`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: Seasonality in the cross-section of stock returns☆ (Steve Heston, Ronnie Sadka, 2008). https://doi.org/10.1016/j.jfineco.2007.02.003
- Found by: openalex (`doi:10.1016/j.jfineco.2007.02.003`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's widely documented signal, that a stock's past return in the same calendar month predicts its return in that month, needs only daily prices and can be tested long-short on point-in-time S&P 500 members. Only the first two annual lags fit in the available history.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by taking the last non-missing close within each calendar month of the history passed in; the decision date is the month-end of month t (index 0). P(-12) is the month-end 12 calendar months before it. Do not forward-fill across months with no data: a missing month-end makes that R missing. Break ties deterministically (sort by signal, then ticker). Make sure the sum of absolute weights does not exceed 2 through floating-point error. The first decision is at the end of December 2017, where R2 will generally be unavailable.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 506 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review same-month-seasonality-heston-2008 --match yes` (or `--match no --note "..."`)
