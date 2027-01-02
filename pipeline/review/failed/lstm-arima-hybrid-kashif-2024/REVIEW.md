# Walk-Forward LSTM-ARIMA Hybrid Forecast, Long-Short S&P 500 (`lstm-arima-hybrid-kashif-2024`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: LSTM-ARIMA as a Hybrid Approach in Algorithmic Investment Strategies (Kamil Kashif, Robert Ślepaczuk, 2024). https://arxiv.org/abs/2406.18206
- Found by: arxiv (`arxiv:2406.18206#lstm-arima-hybrid-long-short`); text used: full text (https://arxiv.org/html/2406.18206), read in memory, references and proofs removed (6,358 characters)
- One of several strategies in this paper: LSTM-ARIMA hybrid long-short: The paper's headline rule: an LSTM fed with the S&P 500 close, VIX, volume and ARIMA residuals forecasts the next close, with daily long or short by forecast direction (also tested on FTSE 100 and CAC 40). Walk-forward of 1000 training, 250 validation and 250 test sessions, 20-trial random search (section 4.9), choosing among the five lowest-validation-loss models the one with the smallest train-validation gap in modified information ratio (section 4.7).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a daily long-short LSTM-ARIMA rule whose inputs (S&P 500 close, VIX, index volume, ARIMA residuals) are all available and whose network can be trained inside the price window. It differs clearly from the ARIMA-only entry, but it is a loose copy because scaling and several other details that matter are not stated.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.4556, annual return: 0.0892, annual vol: 0.1958
- Where: Table 2 (S&P 500), Long Short panel, LSTM-ARIMA row, out of sample 2005-2023 with 0.1% costs. The ratio is the paper's IR* (compound annual return divided by volatility, no risk-free rate), not a labelled Sharpe ratio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract); our own choice: Trading SPY as the stand-in for the S&P 500 index.
- Rule 2: found in the paper (Figure 4 note, Section 4.4); our own choice: The first block starts at the first session of our data.
- Rule 3: found in the paper (Section 4.3, step 1); our own choice: Fitting window of 1250 in-sample sessions, frozen coefficients over the test sessions, constant taken from the general formula.
- Rule 4: found in the paper (Section 4.9.3)
- Rule 5: found in the paper (Section 4.9.2); our own choice: Input windows may reach into the preceding segment.
- Rule 6: our own choice: Min-max scaling to 0 to 1 fitted on the training sessions.
- Rule 7: found in the paper (Section 4.9.2); our own choice: Equal size for stacked layers, dropout placement and how the sigmoid activation is applied inside the LSTM.
- Rule 8: found in the paper (Section 4.9); our own choice: Restoring the best-epoch weights and using fixed seeds.
- Rule 9: found in the paper (Section 4.9); our own choice: Distinct draws, redrawn for each block.
- Rule 10: found in the paper (Section 4.7); our own choice: IR** computed before costs, and the fallback when every trial is excluded.
- Rule 11: found in the paper (Section 4.8); our own choice: Keeping the previous position on an exact tie, and cash before the first test block.

## Notes from extraction to coding
Compute load is the main risk. There are 20 trainings per block, about 7 blocks, and networks of up to 2 x 500 units. Write a vectorised numpy LSTM with analytic backpropagation through time, use float32, and cache each block's fitted ARIMA and chosen network, keyed by block number, so daily calls only run a forward pass. Do not shrink the grid, the trial count or the epoch limit without recording it as a deviation.

Request the full history so far. Block positions are counted from the first session of 2015, so they never shift between runs. Seed every random generator from the block number and trial number so that backtest and live runs agree. The first decision is made on the last validation session of block 1 (it forecasts the first test day).

Keras-like defaults: Glorot-uniform input weights, orthogonal recurrent weights, zero biases with forget-gate bias 1, inverted dropout, training batches shuffled each epoch. Adam and Nadam use beta1 0.9, beta2 0.999, eps 1e-7; Adagrad uses initial accumulator 0.1 and eps 1e-7.

ARIMA: estimate on first differences by conditional sum of squares with Gaussian likelihood, for example Hannan-Rissanen starting values refined by Gauss-Newton. Use the same effective sample for all 49 orders so the AICs are comparable. Reject non-stationary or non-invertible solutions. k counts the AR and MA terms, the constant and the variance. The first few days of a window without a residual get 0.

Forward-fill any missing VIX value or missing or zero index volume. SPY is the only instrument with a non-zero weight; ^GSPC and ^VIX are always 0. In the IR** calculation, the position set at t earns the index return from t to t+1, as the paper does; only the live trading is lagged by the engine. A drawdown of zero should make IR** undefined, and such a trial is skipped.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 2100 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lstm-arima-hybrid-kashif-2024 --match yes` (or `--match no --note "..."`)
