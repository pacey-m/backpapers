# Walk-Forward ARIMA Next-Day Forecast, Long-Short S&P 500 (`arima-forecast-kashif-2024`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: LSTM-ARIMA as a Hybrid Approach in Algorithmic Investment Strategies (Kamil Kashif, Robert Ślepaczuk, 2024). https://arxiv.org/abs/2406.18206
- Found by: arxiv (`arxiv:2406.18206`); text used: full text (https://arxiv.org/html/2406.18206), read in memory, references and proofs removed (6,358 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The headline LSTM-ARIMA long-short rule is computable from our data, but the paper omits the scaling of inputs and target and how the residuals are built inside the walk-forward, so its copy would be low. The paper's own ARIMA long-short rule can be copied at medium, so it is described here and the hybrid is listed first in other_strategies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.4511, annual return: 0.0866, annual vol: 0.1919
- Where: Table 2, Long Short panel, ARIMA row, S&P 500, out of sample 2005-01-25 to 2023-08-30, costs 0.1%. The Sharpe figure is the paper's information ratio IR* (compounded annual return divided by annual standard deviation, 45.11%), not a formally defined Sharpe ratio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.1, Base case results); our own choice: SPY as the traded instrument for the S&P 500 index
- Rule 2: found in the paper (Section 8, Conclusion); our own choice: decision at 15:59 with that price used as the day's close
- Rule 3: found in the paper (Section 4.9, Hyperparameter Tunning); our own choice: anchoring the first window at the start of available data
- Rule 4: found in the paper (Section 4.3, step 1; ranges in Section 4.9.1)
- Rule 5: found in the paper (Section 4.9.1, ARIMA); our own choice: conditional sum of squares estimation, common sample across orders, parameter count and discarding unstable fits
- Rule 6: found in the paper (Section 1, Introduction); our own choice: coefficients fixed within each block with one-step-ahead forecasts
- Rule 7: found in the paper (Section 4.8, Strategy); our own choice: keeping the previous position on an exact tie

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules trade the ARIMA benchmark, but the main result is long-short LSTM-ARIMA, computable from SPY close and volume, VIX and ARIMA residuals. Use it: 1000/250/250 walk-forward, 20-trial random search (section 4.9), pick the smallest train–validation IR gap among five lowest-loss models, trade the sign of forecast minus close. (the paper: "the LSTM-ARIMA algorithm outperforms all the other algorithms across")

## Notes from extraction to coding
Intraday strategy: decision time "close-1", fill one minute later. The model needs only one price per session: a past session's close is the close of its last bar, and today's value is the close of the last completed bar at 15:59. Use 1-minute bars if that much history can be held; avoid 60-minute bars, whose last completed bar ends well before 15:59.

Anchor the walk-forward blocks to the first session of available data (early 2016), so they do not depend on when the function is called. With n = number of sessions from that first session up to and including today, trade once n >= 1250. The first block's forecasts are made at sessions n = 1250..1499, fitted on closes 1..1250. The n = 1250 decision uses today's 15:59 price as the last point of the window, which is acceptable. Block k = floor((n-1250)/250) is fitted on closes 250k+1 .. 250k+1250. The fit must use only those closes, so it is identical on every day of the block (it may be cached, but must be reproducible from history alone).

Estimation: for d = diff(close), the model is d_t = c + sum phi_i d_{t-i} + e_t + sum theta_j e_{t-j}. Condition on the first 6 differences and set pre-sample residuals to 0. Starting values can come from Hannan-Rissanen (a long AR regression for residuals, then OLS). Refine with deterministic Gauss-Newton / Levenberg-Marquardt with a fixed iteration cap. Pure AR orders are plain OLS. ln L = -(N/2)(ln(2*pi*SSE/N) + 1). Check stationarity and invertibility with the roots of the companion matrices (all moduli < 1). On AIC ties take the smaller p+q, then the smaller p. The (0,1,0) model with a constant is always valid, so a model always exists.

When forecasting, run the residual recursion from the start of the current estimation window through today's close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review arima-forecast-kashif-2024 --match yes` (or `--match no --note "..."`)
