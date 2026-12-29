# Random Forest Direction Forecast on MENA Equity Markets (`rsi-mena-etf-hemdan-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Testing Weak-Form Market Efficiency in MENA Equity Markets: Evidence from Traditional Econometrics and Machine Learning Approaches (Mostafa Mohamed Hemdan, 2026). https://doi.org/10.64190/abj.2026.82
- Found by: openalex (`doi:10.64190/abj.2026.82#random-forest-direction-forecast-on-mena-etfs`); text used: full text (https://aradojournal.org/index.php/abj/article/download/82/151), read in memory, references and proofs removed (13,371 characters)
- One of several strategies in this paper: Random forest direction forecast on MENA ETFs: A random forest classifies next month's direction from two lagged monthly returns and a 5-month moving average, with an 80/20 chronological train/test split, on EIS, KSA, KWT, QAT and UAE, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's random forest uses only lagged monthly returns and a 5-month moving average to forecast next month's direction, so it can be tested on country ETFs for five of its markets. The training history is much shorter than the paper's and the trading rule is barely specified, so it is a loose test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, Data Collection)
- Rule 2: found in the paper (Section 4.7, Machine Learning (Random Forest Classifier)); our own choice: Two lags are read from the feature-importance list; the moving average is taken over returns.
- Rule 3: found in the paper (Section 3.2.6); our own choice: Coding a zero return as class 0.
- Rule 4: found in the paper (Section 3.2.6); our own choice: Monthly refit on the available history instead of one split; minimum of 18 samples.
- Rule 5: found in the paper (Section 3.2.6); our own choice: All forest settings and the random seed.
- Rule 6: found in the paper (Section 3.2.6); our own choice: Long or cash positions, the 0.5 threshold and equal 20% slices.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade four ETFs at 25% each and drop Kuwait only to avoid delaying the backtest. The paper runs the random forest on Kuwait too, and KWT is available. Add KWT with 20% slices, holding its slice in cash until it has enough samples. (the paper: "Kuwait (F1 = 60%), and Bahrain (F1 = 60%) show moderate predictability")

## Notes from extraction to coding
Take the last close of each calendar month in the history as that month's price. The history passed on a rebalance date ends on the month-end itself. Drop months with a missing price for an ETF (KSA starts in September 2015, KWT in September 2020). The first return needs two month-end prices, and the first sample with full features needs five returns. An ETF with fewer than 18 training samples keeps its 20% slice in cash; do not redistribute it to the others.

Implement the CART forest in numpy. Seed a fresh np.random.RandomState(42) for each ETF at each decision date, so results do not depend on call order. Candidate thresholds are midpoints between consecutive distinct values of the chosen feature. If the drawn feature is constant in a node, try the other features in random order before making a leaf. A bootstrap sample with a single class gives a single-leaf tree. A probability of exactly 0.5 means cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rsi-mena-etf-hemdan-2026 --match yes` (or `--match no --note "..."`)
