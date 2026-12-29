# Low-Variance Spread Minus Low-Beta Spread (`beta-matched-momentum-spread-alonso-2026`)

- Outcome: **failed** on 2026-12-29 (AI-generated, unverified)
- Paper: Low Risk, Momentum and the Choice of Benchmark (Miquel Noguer Alonso, 2026). https://doi.org/10.5281/zenodo.25396173
- Found by: openalex (`doi:10.5281/zenodo.25396173#low-variance-minus-low-beta-spread`); text used: full text (https://zenodo.org/records/25396174/files/Low_Risk_Momentum_and_the_Choice_of_Benchmark.pdf), read in memory, references and proofs removed (10,133 characters)
- One of several strategies in this paper: Low variance minus low beta spread: Monthly on individual stocks: long the low-minus-high decile spread sorted on 60-day total return variance, and short the low-minus-high decile spread sorted on market beta (June rankings, up to 60 months of data). The two market exposures largely cancel.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a low-minus-high variance decile spread less a low-minus-high beta decile spread, and both sorts need only prices. It can be tested on S&P 500 members, with equal weights and a shorter beta history.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0738, annual vol: None
- Where: Table 1, row 'Difference 1963–2025' (750 months): annualised arithmetic mean of 7.38 points for the variance spread minus the beta spread. Value-weighted French deciles, gross of costs, each spread at full size (our rules hold half that size). No Sharpe ratio or volatility is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, Portfolio construction and estimated exposures); our own choice: S&P 500 members as the universe and SPY as the market series
- Rule 2: found in the paper (Section 2.1, Portfolio construction and estimated exposures)
- Rule 3: found in the paper (Section 2.1, Portfolio construction and estimated exposures); our own choice: minimum of 16 months, SPY as the market, total rather than excess returns
- Rule 4: found in the paper (Section 2.1, Portfolio construction and estimated exposures); our own choice: equal weighting and floor(N/10) decile size
- Rule 5: found in the paper (Section 2.1, Portfolio construction and estimated exposures); our own choice: half scale and holding nothing when a sort has fewer than 10 stocks

## Notes from extraction to coding
The June ranking date is the last session of June of the current year if the decision month is June or later, otherwise of the previous year. Cut the price history at that date before computing monthly returns. Month-end closes are the last available session of each calendar month in the window. A monthly return is valid only if both month-end closes exist for the stock (no forward fill across gaps), and the regression uses months where both the stock and SPY are valid. Keep at most the last 60 returns. SPY must be excluded from both rankings, unless the engine already separates it from index members. A stock must have a price on the decision date to be eligible. Variance uses the last 60 daily returns (61 closes), skipping missing ones. Break ranking ties by ticker name for determinism. Build the four deciles separately and then sum the weights per ticker. Netting only lowers gross exposure, which is at most 2.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 700 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review beta-matched-momentum-spread-alonso-2026 --match yes` (or `--match no --note "..."`)
