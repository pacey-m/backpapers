# Three-Speed MACD Trend Following Across Futures (`macd-futures-trend-pu-2023`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Network Momentum across Asset Classes (Xingyue Pu, Stephen Roberts, Xiaowen Dong, Stefan Zohren, 2023). https://arxiv.org/abs/2308.11294
- Found by: arxiv (`arxiv:2308.11294#macd-trend-baz-et-al`); text used: full text (https://arxiv.org/html/2308.11294), read in memory, references and proofs removed (6,973 characters)
- One of several strategies in this paper: MACD trend (Baz et al.): Daily positions in each future equal to the average of three normalised MACD indicators, each passed through the response function y*exp(-y^2/4)/0.89, with inverse-volatility sizing and no fitted model.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a model-free MACD trend strategy that needs only daily futures prices, and most of its markets are available. It uses no network or fitted model, so it differs from the main network momentum entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.699, annual return: 0.103, annual vol: 0.147
- Where: Table 1, Panel B (signals rescaled to 15% portfolio volatility), MACD row; 64 futures, out-of-sample 2000-2022, before transaction costs. Panel A (raw signals, without the portfolio-level scaling) gives a Sharpe of 0.516.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, Dataset); our own choice: The subset of 36 CME markets and execution at the next close
- Rule 2: found in the paper (Section 2.2, Momentum Features)
- Rule 3: found in the paper (Section 2.2, after Eq. (3))
- Rule 4: found in the paper (Section 2.2, last paragraph); our own choice: Applying the feature winsorisation to the MACD benchmark
- Rule 5: found in the paper (Section 4.1, Strategy Candidates, Eq. (10))
- Rule 6: found in the paper (Section 3.2, after Eq. (9)); our own choice: Annualisation with 252 sessions
- Rule 7: found in the paper (Section 3.2, Eq. (9))
- Rule 8: found in the paper (Section 4.2, Portfolio Performance); our own choice: Volatility estimator for the portfolio: 60-session exponentially weighted standard deviation of past first-layer returns, annualised with 252
- Rule 9: our own choice: Gross exposure cap of 2

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules drop portfolio-level scaling, following Table 1 Panel A. The authors' headline and comparison version (Panel B) adds a second layer targeting 15% annualised portfolio volatility. It is computable: scale the MACD portfolio to 15%, then apply the gross cap of 2 only where it binds. The engine limit does not justify removing the whole layer. (the paper: "we apply an additional layer of volatility scaling at the portfolio level")

## Notes from extraction to coding
Compute everything per market on its own non-missing price series, then take the value at the decision date. A market with no usable value that day gets weight 0 and is not counted in N. EWMA of prices: ewm(alpha=1/J, adjust=False).mean(). Rolling standard deviations use full windows (63 and 252 observations), so the first valid y needs about 315 sessions. Winsorisation: on each y series use ewm(halflife=252).mean() and .std() computed up to and including each date, then clip (the current value is included in these statistics). Market volatility: daily simple returns, ewm(span=60, min_periods=60).std() * sqrt(252). Guard against zero standard deviations (treat as missing).

Portfolio-level layer: build the full panel of first-layer weights W for every past date, then port_ret = (W.shift(1) * returns).sum(axis=1), starting only from the first date that has valid weights on the previous session (do not include the all-zero warm-up days). Use port_ret.ewm(span=60, min_periods=60).std() * sqrt(252) at the decision date. Before that estimate exists, or if it is zero, hold no position. The gross cap applies to the final weights only; the first-layer history used for the volatility estimate is neither scaled nor capped. Use all available history (expanding); the minimum needed is about 380 sessions. Rebalance every session with no 'no change' band.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macd-futures-trend-pu-2023 --match yes` (or `--match no --note "..."`)
