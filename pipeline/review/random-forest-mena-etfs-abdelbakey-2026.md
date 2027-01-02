# Random Forest Monthly Direction Forecast on MENA Country ETFs (`random-forest-mena-etfs-abdelbakey-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Testing Weak-Form Market Efficiency in MENA Equity Markets: Evidence from Traditional Econometrics and Machine Learning Approaches (Mostafa Mohamed Hemdan, 2026). https://doi.org/10.64190/abj.2026.82
- Found by: openalex (`doi:10.64190/abj.2026.82#random-forest-direction-forecast-on-mena-etfs`); text used: full text (https://aradojournal.org/index.php/abj/article/download/82/151), read in memory, references and proofs removed (13,371 characters)
- One of several strategies in this paper: Random forest direction forecast on MENA ETFs: A random forest classifies next month's direction from two lagged monthly returns and a 5-month moving average, with an 80/20 chronological train/test split, on EIS, KSA, KWT, QAT and UAE, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a monthly random forest direction forecast (two lagged returns, a 5-month moving average, an 80/20 split) that daily prices can rebuild, and it is a different signal from the RSI entries. It reports only classification accuracy, so the trading rule and model settings are ours and this is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table A.7 note (appendix)); our own choice: ETF stand-ins for the indices and equal 20% slices
- Rule 2: found in the paper (Section 3.1, Data Collection)
- Rule 3: found in the paper (Section 4.7, Machine Learning); our own choice: Moving average taken over prices; exact dating of Lag1 and Lag2
- Rule 4: found in the paper (Section 3.2.6, Random Forest Classifier); our own choice: Binary target as the sign of the next month's return
- Rule 5: found in the paper (Section 3.2.6, Random Forest Classifier); our own choice: Expanding walk-forward refit each month and the 24-month minimum
- Rule 6: our own choice: All forest settings and the random seed
- Rule 7: found in the paper (Section 3.2.6, Random Forest Classifier); our own choice: Long or cash positions, 0.5 threshold, one-month holding and no shorts

## Notes from extraction to coding
Build month-end closes from the daily adjusted closes, dropping NaN before each ETF's listing; the decision date is the last session of its month, so the current month counts as complete. The first feature row needs two monthly returns and five month-end closes. Labelled rows are feature months up to T-1; the prediction row is month T and is never in training. Require at least 24 labelled rows, then train on the first floor(0.8*n).

Write a small CART forest in numpy. Create a fresh np.random.default_rng(42) for each ETF at each decision date, so results do not depend on call order. At each node, visit the three features in random order and use the first one that has at least two distinct values in the node. Split at the midpoint between consecutive distinct values with the lowest weighted Gini, taking the lowest threshold on ties. Make a leaf when the node is pure or all features are constant. A split with no impurity gain is still allowed. If all training labels are one class, the forest predicts that class. A probability of exactly 0.5 means cash.

Return a weight of 0.2 or 0 for every ETF on every month-end. Do not redistribute empty slices. The backtest should start once KWT has 24 labelled months.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review random-forest-mena-etfs-abdelbakey-2026 --match yes` (or `--match no --note "..."`)
