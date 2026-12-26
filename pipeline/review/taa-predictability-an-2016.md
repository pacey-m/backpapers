# Annual Tactical Stock-Bond Allocation from Rates, Term Spread and Dividend Yield (`taa-predictability-an-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Three Essays on Asset Pricing (Byeong-Je An, 2016). https://doi.org/10.7916/d8c82nv1
- Found by: openalex (`doi:10.7916/d8c82nv1`); text used: open-access PDF (https://academiccommons.columbia.edu/doi/10.7916/D87H1X4Q/download), read in memory, references and proofs removed (18,749 characters), cut to the first 200,000 of 246,529 characters
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The second essay gives a tactical stock/bond allocation driven by the short rate, term spread and dividend yield, with published regression coefficients. All three predictors can be approximated from free daily Yahoo series. The private equity and pension essays are theory with no tradable signal.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The universe includes the four ^ signal tickers with weight 0 always. Find the decision row as the last session in the history that falls in December and is that year's final December session. In a December that is still in progress, this is only the current date if it is the last session of the month, which holds on monthly rebalance dates. So if the current date's month is 12, use the current date; otherwise use the last row of the previous year's December. Take the 252-session lag by row position relative to the decision row. Forward-fill ^IRX, ^FVX, ^TNX and ^GSPC before use. If there is not enough history or any input is missing, return zero weights (or no change). Yahoo yield indices are quoted in percent. At the long-run means (r = 0.0386, s = 0.007, d = 0.036) the forecasts should be about 0.0056 per month for stocks and 0.0012 for bonds.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review taa-predictability-an-2016 --match yes` (or `--match no --note "..."`)
