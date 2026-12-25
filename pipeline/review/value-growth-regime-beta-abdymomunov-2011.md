# Value minus Growth, Hedged with Volatility-Regime Betas (`value-growth-regime-beta-abdymomunov-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Time variation of CAPM betas across market volatility regimes (Azamat Abdymomunov, James Morley, 2011). https://doi.org/10.1080/09603107.2011.577010
- Found by: openalex (`doi:10.1080/09603107.2011.577010#value-minus-growth-with-regime-betas`); text used: abstract only (no open full text)
- One of several strategies in this paper: Value-minus-growth with regime betas: Long a US value ETF (IWD) and short a growth ETF (IWF) as a proxy for the paper's book-to-market portfolios, with an SPY hedge set from two-state Markov-switching volatility-regime betas. Rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract's regime-switching CAPM needs only market and portfolio returns, so a value-minus-growth ETF spread hedged with regime-dependent betas can be tested on free daily prices. Only the abstract is available, so the trading rule rests largely on our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Implement EM in numpy only and keep it deterministic.

Initialisation:
- Run OLS of s on m to get a0, b0 and residual variance q0.
- State 0 (calm): mu = mean(m), v = 0.36*var(m), beta = b0, q = 0.7*q0.
- State 1 (turbulent): mu = mean(m), v = 2.56*var(m), beta = b0, q = 1.5*q0.
- alpha = a0.
- Transition matrix [[0.95, 0.05], [0.10, 0.90]], with the initial state distribution set to its stationary distribution.

Iterations: at most 200; stop when the log-likelihood improves by less than 1e-6. Compute emissions in logs or with per-step scaling to avoid underflow. The joint density of (m, s) is N(m; mu_k, v_k) * N(s; alpha + beta_k*m, q_k).

M-step:
- mu_k and v_k are gamma-weighted moments of m.
- alpha, beta_0 and beta_1 come from one weighted least squares solve. Stack both states with regressors [1, m*1{k=0}, m*1{k=1}] and weights gamma_{t,k}/q_k, using the previous q_k.
- Then q_k is the gamma-weighted mean squared residual.
- The transition matrix comes from the smoothed pairwise probabilities, and the initial distribution from the smoothed probabilities at t=0.

Floor v_k at 0.05*var(m) and q_k at 0.05*q0. Determine the high-volatility label after fitting.

Weekly closes: group the daily history by calendar week (for example index.to_period('W-FRI')) and take the last row of each group. Drop weeks with missing prices before computing returns.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review value-growth-regime-beta-abdymomunov-2011 --match yes` (or `--match no --note "..."`)
