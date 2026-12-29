# Cross-Sectional Factor Momentum (Long-Short Equity Factors) (`factor-momentum-ding-2026-2`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Factor Momentum Crashes: The Left Tail of Cross-Sectional Factor Momentum and Its Cost-Adjusted Robustness (铭扬 丁, 2026). https://doi.org/10.5281/zenodo.24842599
- Found by: openalex (`doi:10.5281/zenodo.24842599`); text used: full text (https://zenodo.org/records/24842600/files/manuscript.pdf), read in memory, references and proofs removed (1,626 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal (rank factors on their past returns, long the top half, short the bottom half) uses only returns. Five of the six factors in the paper's first universe can be approximated with ETFs and S&P 500 stocks; long-term reversal needs more price history than the engine supplies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.247, annual return: None, annual vol: None
- Where: Table 2, row FM-A (6 factors), full sample 1932-2026, gross of costs, p. 4; Ken French factors including long-term reversal.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data, Universe A); our own choice: Dropping long-term reversal because of the data limit.
- Rule 2: our own choice: All ETF proxies and the use of BIL as the risk-free rate.
- Rule 3: our own choice: S&P 500 universe, 30% breakpoints, equal weighting and the French-style formation windows, none of which the paper states.
- Rule 4: our own choice: Month-end adjusted closes and the construction of monthly factor returns from proxies.
- Rule 5: found in the paper (Section 4.1, Construction)
- Rule 6: found in the paper (Section 4.1, Construction); our own choice: Two long and two short with the middle factor unheld, because only five factors are used.
- Rule 7: found in the paper (Section 4.1, Construction); our own choice: Netting by instrument and the gross exposure cap of 2.
- Rule 8: found in the paper (Section 4.1, Construction); our own choice: Waiting until every factor has a full signal.

## Notes from extraction to coding
Take month-end closes from the daily window: the last row of each calendar month, with the decision date as the latest month-end. Label it P0 and earlier month-ends P-1, P-2 and so on.

Signal months are k = -11..-1, where month k runs from P(k-1) to P(k).
- STREV for month k sorts on P(k-1)/P(k-2)-1.
- MOM for month k sorts on P(k-2)/P(k-13)-1. This needs P(-24), so 25 month-ends in total.
- Stock prices start in 2016, so the first possible decision is around January 2018. Return no positions before then.

Current baskets for the next month:
- MOM sorts on P(-1)/P(-12)-1.
- STREV sorts on P(0)/P(-1)-1.

Stock eligibility: a stock needs non-NaN prices at both ends of the sorting window, and at both ends of the return month for past factor returns. Current baskets need a valid price on the decision date. Exclude SPY, IWM, IWB, IWD, IWF and BIL from the stock cross-section. SPY is the only one of these that can never be an index member, and none of the six should be sorted as a stock.

Break ties deterministically by ticker order, and factor ties by the order MKT, SMB, HML, MOM, STREV. BIL always gets weight 0. Sum overlapping stock weights from MOM and STREV before computing gross exposure.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 510 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review factor-momentum-ding-2026-2 --match yes` (or `--match no --note "..."`)
