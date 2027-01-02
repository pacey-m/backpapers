# Walk-Forward Logistic-Regression Momentum on Ether (`logit-momentum-eth-gundogan-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Surviving the Fee Wall: A Deflated-Sharpe, Overfitting-Aware Benchmark of Retail Algorithmic Trading Strategies for Sub-$5,000 Accounts (Dogukan Ali Gundogan, 2026). https://doi.org/10.5281/zenodo.21187189
- Found by: openalex (`doi:10.5281/zenodo.21187189#logistic-regression-momentum-on-eth`); text used: full text (https://zenodo.org/records/21187190/files/topic-what-algorithmic-trading-strategies-are-2774ea.pdf), read in memory, references and proofs removed (3,465 characters)
- One of several strategies in this paper: Logistic-regression momentum on ETH: A logistic regression on lagged ETH returns and volatility, long when the predicted probability exceeds a threshold and otherwise in cash, with lags, window, regularisation and threshold fitted walk-forward.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests a logistic-regression momentum classifier on ETH with a stated search space and walk-forward scheme, and daily ETH-USD closes are enough to compute it. It is a different signal family and instrument from the entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.073, annual vol: None
- Where: Table 2, row 'Logistic momentum ETH', out-of-sample net CAGR under the 10 bps retail preset, on synthetic data (max drawdown -38.7%, DSR p 0.27, PBO 0.72). No Sharpe ratio or volatility is reported for this cell.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Problem Formulation); our own choice: Daily UTC closes for this model.
- Rule 2: found in the paper (Table 1, Logistic momentum rows); our own choice: Volatility as the sample standard deviation of daily simple returns.
- Rule 3: our own choice: Next-day return sign as the target and a common set of training days for all candidates.
- Rule 4: found in the paper (Table 1, Logistic momentum rows); our own choice: L2 loss form, unpenalised intercept and feature standardisation.
- Rule 5: found in the paper (Section 5, Configuration); our own choice: Expanding-window reading, refit calendar, first refit date and frozen coefficients between refits.
- Rule 6: found in the paper (Table 1 caption); our own choice: Seeded random search with one fixed candidate set instead of TPE.
- Rule 7: found in the paper (Section 3, Objective, overfitting gate, and trials correction); our own choice: Annualisation by 365 and a score of 0 for a candidate that is never long.
- Rule 8: found in the paper (Table 1, Logistic momentum rows); our own choice: Strictly-above comparison, full weight when long, and the expected share of time in cash.

## Notes from extraction to coding
Draw the candidates once with rng = np.random.RandomState(42). For each of the 50, in this order: L = rng.randint(3, 11), W = rng.randint(10, 61), C = 10 ** rng.uniform(-4, 1), threshold = rng.uniform(0.50, 0.65).

Fit the logistic regression with Newton/IRLS from zero coefficients, at most 100 iterations, tolerance 1e-8, with step halving if the loss rises. The intercept is not penalised. A feature with zero standard deviation is set to 0. If the training targets are all one class, predict that class frequency.

Refit dates are the last calendar day of the even months, from 2018-06-30. On a refit day, use the new model for that day's decision. The result must depend only on history up to the last refit date: if the first call falls between refit dates, fit on the data cut at the most recent refit date. Cache the fitted model by refit date.

Standardisation statistics come from the training days of that refit and are reused for the daily predictions.

In the in-sample score, the position before the first training day is 0, so an initial entry is charged. The 0.10% there is the paper's fee assumption inside the fitting objective only; the engine charges actual trading costs itself. Ties go to the candidate drawn first. A candidate with zero standard deviation of net returns scores 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review logit-momentum-eth-gundogan-2026 --match yes` (or `--match no --note "..."`)
