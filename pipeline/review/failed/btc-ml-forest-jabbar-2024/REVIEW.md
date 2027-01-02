# Random Forest Long/Short Timing of Bitcoin (`btc-ml-forest-jabbar-2024`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: A Comprehensive Analysis of Machine Learning Models for Algorithmic Trading of Bitcoin (Abdul Jabbar, Syed Qaisar Jalil, 2024). https://arxiv.org/abs/2407.18334
- Found by: arxiv (`arxiv:2407.18334`); text used: full text (https://arxiv.org/html/2407.18334), read in memory, references and proofs removed (4,163 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests a daily long/short Bitcoin strategy driven by machine-learning forecasts from price data and named technical indicators, all of which can be rebuilt. Hyperparameters, indicator settings and the exact inputs are not reported, so it is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 8.68, annual return: None, annual vol: None
- Where: Table I, RandomForestClassifier, 21-day window, forward test (August to October 2023): Sharpe 8.68, PNL 15.38% over the period, 10 trades. The backtest (February to July 2023) shows Sharpe 6.30, PNL 87.75%, 40 trades. The paper does not say how the Sharpe ratio is annualised.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section III-A, last paragraph); our own choice: decision time at 24:00 UTC and fill timing
- Rule 2: found in the paper (Section III-A, preprocessing); our own choice: which series are transformed; including volume
- Rule 3: found in the paper (Section III-A, technical indicators); our own choice: indicator settings and scaling
- Rule 4: found in the paper (Section III-C); our own choice: treating the window as the model's input length
- Rule 5: found in the paper (Section III-B); our own choice: label defined as the sign of the next day's close-to-close return
- Rule 6: found in the paper (Section III-E); our own choice: training starts where our data starts; model kept frozen after October 2023
- Rule 7: found in the paper (Section III-B1, item 17); our own choice: all hyperparameters and the random seed
- Rule 8: found in the paper (Section III-B); our own choice: full 100% position size and 0.5 probability cut-off

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules refit yearly on an expanding window, so early models learn from only about two years. The paper trains once on January 2013 to January 2023, then tests later data. Fit once on all history from 2015 through January 2023, without refits, and trade from February 2023; over three backtest years remain. (the paper: "The training dataset spans a decade, from January 2013 to January 2023")

## Notes from extraction to coding
Intraday mode with one bar per day and a single decision at "close". Request all daily bars so far (expanding history), because the frozen model's training data must be rebuilt from the start of the data on every call.

The backtest must start with the decision at the close of 31 January 2023. Set the warm-up or history requirement so that no flat days before February 2023 enter the results.

Fit exactly one forest, on samples whose label day is on or before 2023-01-31, and cache it. It must depend only on data up to that date, so that a fresh call at any later date gives the same model. Seed with np.random.default_rng(0).

Implement the random forest in numpy. Vectorise the split search over the 15 candidate features in each node. If none of the drawn features offers a valid split, keep drawing from the remaining features before making a leaf, as scikit-learn does.

Drop training samples with any NaN or infinite feature. If volume is zero on a day, set the volume log difference and accumulation feature to 0. If the current input has a missing value, hold weight 0.

Parabolic SAR: start in an uptrend on the first bar, with SAR at the first low and extreme point at the first high. Use the usual rule that SAR cannot cross the prior two bars' lows (uptrend) or highs (downtrend). It is recursive from the start of the data.

Money Flow Index: days with unchanged typical price count in neither sum. If both sums are zero, use 0.5.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-ml-forest-jabbar-2024 --match yes` (or `--match no --note "..."`)
