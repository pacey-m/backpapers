# Stock Market Timing with a Relative T-Bill Yield Predictive Regression (`predictive-regression-country-giot-2010`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: On the statistical and economic performance of stock return predictive regression models: an international perspective (Pierre Giot, Mikael J. K. Petitjean, 2011). https://doi.org/10.1080/14697680903468971
- Found by: openalex (`doi:10.1080/14697680903468971`); text used: full text (https://research.dial.uclouvain.be/server/api/core/bitstreams/b8752302-c3f6-4d62-8dcd-822894ba425b/content), read in memory, references and proofs removed (3,302 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a monthly switch between stocks and T-bills driven by a predictive regression, and singles out the relative short-term yield as the most informative predictor. The US version can be built from free daily data; the other markets lack local short-term rates in our data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.4539, annual return: None, annual vol: None
- Where: Table 3 (one-month horizon, out of sample, net of transaction costs), Sharpe ratio panel, STY predictive regression, OLS row, United States column (last value in the row, matched by column order).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.2, Out-of-sample economic analysis); our own choice: Holding BIL as the risk-free instrument and SPY as the stock index; long-or-T-bill reading follows the 0/1 indicator in the performance formulas.
- Rule 2: found in the paper (Section 3, Data); our own choice: Nominal instead of real returns, because no CPI series is available.
- Rule 3: found in the paper (Section 3, Data); our own choice: The 12-month average includes the current month.
- Rule 4: found in the paper (Section 2.1, footnote 1); our own choice: The 100 observations are counted as month-end closes from the start of the data.
- Rule 5: found in the paper (Section 2.1, Campbell and Thompson restrictions); our own choice: Applying the restriction to the trading forecasts.
- Rule 6: found in the paper (Section 2.2, Out-of-sample economic analysis); our own choice: The threshold is the nominal yield at R divided by 12.
- Rule 7: found in the paper (Section 2.2, Out-of-sample economic analysis); our own choice: A tie goes to T-bills.

## Notes from extraction to coding
Build month-end series from the daily data up to the decision date, forward-filling a missing ^IRX value. The first valid z needs 12 month-end ^IRX values (December 2015 if data start in January 2015). Require at least 100 month-end SPY closes before the first decision; before that, take no position so that the backtest starts at the first valid decision. Estimate with numpy.linalg.lstsq on [1, z_t, y_t] against y_{t+1}; the last regression pair is (z_{R-1}, y_{R-1}) -> y_R. Truncate beta with min(beta, 0) without re-estimating. The paper's second restriction (a negative forecast equity premium is set to zero) changes no position under the strictly-above rule, so it needs no code.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review predictive-regression-country-giot-2010 --match yes` (or `--match no --note "..."`)
