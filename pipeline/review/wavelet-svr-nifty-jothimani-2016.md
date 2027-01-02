# Wavelet and SVR Weekly Forecast Timing of the Nifty 50 (`wavelet-svr-nifty-jothimani-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Discrete Wavelet Transform-Based Prediction of Stock Index: A Study on National Stock Exchange Fifty Index (Dhanya Jothimani, Ravi Shankar, Surendra S. Yadav, 2016). https://arxiv.org/abs/1605.07278
- Found by: arxiv (`arxiv:1605.07278`); text used: full text (https://arxiv.org/pdf/1605.07278), read in memory, references and proofs removed (5,799 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state buy and sell rules based on a Haar wavelet plus SVR forecast of the weekly Nifty 50, and the signal needs only the index's own past prices. An ETF on the same index can be traded, but several SVR settings are not stated, so the copy is loose.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.3); our own choice: Weeks follow the NYSE calendar and the trade is at the close, not the open
- Rule 2: found in the paper (Section 3.1); our own choice: Which day stands for the week, taken from the trading section; start in 2015
- Rule 3: found in the paper (Section 3.2, b); our own choice: Causal filter without circular boundary; first 7 weeks dropped
- Rule 4: found in the paper (Section 3.3, a); our own choice: The outcome is kept fixed rather than re-tested
- Rule 5: found in the paper (Section 3.3, c); our own choice: Mean and standard deviation taken from the training window
- Rule 6: found in the paper (Section 3.3, SVR Model); our own choice: Kernel, gamma, epsilon values and 5-fold cross-validation
- Rule 7: found in the paper (Section 3.3, c); our own choice: 286-week minimum, expanding window and refit every 52 weeks
- Rule 8: found in the paper (Section 3.3, d)
- Rule 9: found in the paper (Section 4.3, Rule 1); our own choice: Position size of 100% of NAV
- Rule 10: found in the paper (Section 4.3, Rule 2)
- Rule 11: found in the paper (Section 4.3, error index and Rule 3); our own choice: Priority of the stop over a new buy signal

## Notes from extraction to coding
Detecting the decision day: today's ISO year-week differs from that of the previous row. Build the weekly series from the first row of each ISO week, after forward-filling ^NSEI. N = number of weekly closes up to and including today. ^NSEI always gets weight 0.

Training samples for subseries s with lag p: input (s[t-1], ..., s[t-p]), target s[t], using only weeks inside the training window. W3 and V3 use the differenced series.

SVR solver (numpy only): let beta = alpha - alpha*. Minimise 0.5 b'(K+1)b - y'b + eps*||b||_1 subject to |b_i| <= C. Use FISTA: gradient step with 1/L (L = largest eigenvalue of K+1), then soft-threshold by eps/L, then clip to [-C, C]. Start from zero and use a fixed iteration count (about 2000). All 40 (C, eps) pairs can be solved at once as columns of one matrix for each fold. Predict with sum_i beta_i (K(x_i, x) + 1). Ties in the cross-validation error go to the smaller C, then the larger epsilon.

Cache the fitted models by training length n so that the search runs only once per refit. The result must not depend on the order of calls.

For E(k), E(k-1) and E(k-2), compute the three past forecasts with the model currently in force, each using only data up to the week before the forecast week. Exact equality of forecast and close means no change. Return 'no change' when neither a buy, a sell nor the stop applies. Check the stop first, then the buy and sell rules.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: speed: the whole backtest did not finish within 20 minutes. weights() does too much at each decision: return early when nothing can change, cut the window to the rows needed, and work on numpy arrays (to_numpy, reduceat) instead of pandas groupby, apply or loops over rows

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review wavelet-svr-nifty-jothimani-2016 --match yes` (or `--match no --note "..."`)
