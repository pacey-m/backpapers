# Stock Market Timing with a Term-Spread Predictive Regression (`term-spread-timing-giot-2011`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: On the statistical and economic performance of stock return predictive regression models: an international perspective (Pierre Giot, Mikael J. K. Petitjean, 2011). https://doi.org/10.1080/14697680903468971
- Found by: openalex (`doi:10.1080/14697680903468971#term-spread-predictive-regression-timing-us`); text used: full text (https://research.dial.uclouvain.be/server/api/core/bitstreams/b8752302-c3f6-4d62-8dcd-822894ba425b/content), read in memory, references and proofs removed (3,302 characters)
- One of several strategies in this paper: Term-spread predictive regression timing (US): Each month, hold the S&P 500 if a recursive regression on the negative of the term spread (log long government yield minus log short yield) and the latest monthly return forecasts more than the T-bill rate, otherwise hold T-bills. The authors test it on US stocks at the one-month horizon.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states a monthly switching rule between stocks and T-bills driven by a predictive regression on the term spread, and reports its US result; Yahoo yield indices and ETFs can reproduce the signal. It uses a different signal from the relative T-bill yield entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.4888, annual return: None, annual vol: None
- Where: Table 3 (1-month horizon, out of sample, net of transaction costs), Sharpe ratio panel, TSP predictor, OLS row, United States column.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data); our own choice: Yahoo tickers SPY, BIL, ^IRX and ^TNX in place of the GFD series
- Rule 2: found in the paper (Section 3, Data); our own choice: BIL's monthly return as the T-bill return
- Rule 3: found in the paper (Section 3, Data); our own choice: 0.01% floor on the bill yield
- Rule 4: found in the paper (Section 2.1, footnote 1); our own choice: window starts in 2015; 100 observations counted as monthly returns
- Rule 5: found in the paper (Section 2.1); our own choice: applying the restriction to the trading forecast; choosing the OLS version
- Rule 6: found in the paper (Section 2.2); our own choice: a forecast of exactly zero goes to T-bills
- Rule 7: found in the paper (Section 2.2); our own choice: execution at the next session's close

## Notes from extraction to coding
Build month-end series from all history up to the decision date (the last row is the current month-end). The first month-end is January 2015, so the first return is February 2015; require at least 100 returns (that gives 99 regression pairs) and return all-zero weights before that. Use np.linalg.lstsq with columns [1, z_t, y_t] and target y_{t+1}. If beta > 0, set beta = 0 without re-estimating alpha or gamma. Forward-fill missing yield values before applying the 0.01 floor. Yields are used in percent as quoted; only their ratio matters apart from the floor. The history needed is about 2,100 daily sessions, so request the full expanding window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review term-spread-timing-giot-2011 --match yes` (or `--match no --note "..."`)
