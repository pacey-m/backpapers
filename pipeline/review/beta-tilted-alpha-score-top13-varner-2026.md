# Beta-Tilted Single-Index Score with Forecast-Band Rebalancing (Top 13 S&P 500 Stocks) (`beta-tilted-alpha-score-top13-varner-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Interpretable Allocation and Model-Predictive Rebalancing of Equity Portfolios, Tested on Real and Synthetic Markets (Jeffrey D. Varner, 2026). https://arxiv.org/abs/2611.03022
- Found by: arxiv (`arxiv:2611.03022`); text used: full text (https://arxiv.org/html/2611.03022), read in memory, references and proofs removed (11,068 characters), cut to the first 200,000 of 200,532 characters
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's global score rule (13 highest scores, Cobb-Douglas weights, forecast-band and drawdown re-planning) can be computed from daily prices of S&P 500 members and SPY. The earlier entry wrongly described monthly rebalancing and left out the re-planning controller.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Methods); our own choice: Fill at the next close instead of the next open, and the 253-close eligibility requirement.
- Rule 2: found in the paper (Section 3.1); our own choice: Truncating the fit to 252 growth rates without the calibration prior.
- Rule 3: found in the paper (Section 3.1)
- Rule 4: found in the paper (Section 2, Related Work)
- Rule 5: found in the paper (Section 3.1, selection rules); our own choice: Tie-break by ticker.
- Rule 6: found in the paper (Section 3.2)
- Rule 7: found in the paper (Section 1, Introduction)
- Rule 8: found in the paper (Section 3.2)
- Rule 9: found in the paper (Section 2, Related Work and Section 3.3); our own choice: Exact moments instead of simulated paths, and cash held flat.
- Rule 10: found in the paper (Section 3.3)
- Rule 11: found in the paper (Section 3.3)
- Rule 12: our own choice: The yearly restart and replay of the controller.

## Notes from extraction to coding
Replay: on each call, find the first session of the current calendar year in the price history and simulate the controller from it to today using only data up to each simulated day. Return weights only if today is a re-plan day in the replay. Otherwise return no change. If nothing is held yet (the first backtest call falls mid-year), return the replay's current target weights.

Replayed value: a re-plan decided at day t0 takes effect at the close of t0+1. Until then the old book (cash at the yearly restart) applies. Afterwards shares are fixed, so value = value at t0+1 × (sum of w_i × S_i(t)/S_i(t0+1) + cash weight). The band compares value(t)/value(t0) with the forecast for tau = t - t0. A held stock with a missing price keeps its last price.

Forecast, with dt = 1/252: m_i = exp(tau × (mu_i × dt + 0.5 × Sigma_ii × dt^2)). Mean = sum of w_i × m_i + cash. Variance = sum over i,j of w_i w_j m_i m_j (exp(tau × Sigma_ij × dt^2) - 1).

Optimiser (numpy only): maximise sum of gamma ln w - (lambda/2) w'Sigma w by coordinate updates. Each coordinate is the positive root of lambda Sigma_ii w^2 + (lambda × sum over j != i of Sigma_ij w_j + nu) w - gamma_i = 0, clipped at the cap. Bisect nu >= 0 for the budget and, only if the volatility cap is violated at lambda = 0, bisect lambda until sqrt(w'Sigma w) = 2.741. At lambda = 0 the solution is w_i = min(cap, gamma_i/nu).

On a band-exit day, pick first and then allocate. A pick also resets the 21-session pick timer. Use weighted means (not ddof corrections) for the exponentially weighted variance. SPY's weight is always 0, and it is excluded from stock selection even though it is in the data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review beta-tilted-alpha-score-top13-varner-2026 --match yes` (or `--match no --note "..."`)
