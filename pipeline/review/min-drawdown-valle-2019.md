# Minimal Average Drawdown Portfolio of S&P 500 Stocks with Limited Shorting (`min-drawdown-valle-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A nonlinear optimisation model for constructing minimal drawdown portfolios (C. A. Valle, J. E. Beasley, 2019). https://arxiv.org/abs/1908.08684
- Found by: arxiv (`arxiv:1908.08684`); text used: full text (https://arxiv.org/html/1908.08684), read in memory, references and proofs removed (11,434 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states a complete portfolio rule and tests it out of sample, and the S&P 500 instance can be rebuilt from daily closes of point-in-time members. The paper does not say which portfolio to hold when several are equally optimal, so the copy is a loose one.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.694, annual return: None, annual vol: None
- Where: Table 2, S&P 500, case MINAVG-S with proportion limit 0.1, out-of-sample annualised Sharpe ratio (zero risk-free rate, 252 days, zero transaction costs).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, Data and methodology); our own choice: Requiring a close on all 30 window sessions.
- Rule 2: found in the paper (Section 4.1, Data and methodology); our own choice: Anchoring the schedule at the first session of the price data.
- Rule 3: found in the paper (Section 4.1, Data and methodology)
- Rule 4: found in the paper (Section 3.1, below equation (2))
- Rule 5: found in the paper (Section 3.2, Nonlinear formulation)
- Rule 6: found in the paper (Section 4.3, Long and short drawdown portfolios)
- Rule 7: found in the paper (Section 4.1, Data and methodology); our own choice: Successive linear programming in place of the SCIP solver, including its stopping rule.
- Rule 8: our own choice: The whole tie-break among equally optimal portfolios.
- Rule 9: found in the paper (Section 4.1, Data and methodology)

## Notes from extraction to coding
LP set-up: variables long_i and short_i in [0, 0.10] and M_t >= 0, with R_ti = V_it / V_i30 and P_t = sum_i R_ti * (long_i - short_i). Constraints: sum(long - short) = 1, sum(short) <= 0.10, sum(long) <= 1.10, P_t >= 0, and M_t >= P_tau for tau in [max(1, t-20), t]. To save rows, for t <= 21 use M_t >= P_t and M_t >= M_(t-1), because the window starts at day 1; for t = 22..30 write the constraints M_t >= P_tau explicitly. Row generation for violated constraints is also fine if it is deterministic.

First LP: m_t = p_t = 1, which gives 'minimise sum(M_t - P_t)'. Only numpy is allowed, so write a bounded-variable simplex (two-phase or big-M), cold-started at every rebalance from the same kind of initial basis. Use Dantzig pricing with ties broken by lowest column index, and switch to Bland's rule after a run of degenerate pivots to avoid cycling. Use a tolerance of about 1e-9 and a hard cap on pivots. If the solver fails or returns an infeasible point, return no change. Do not use an interior-point or gradient method started from equal weights: it would give a very diversified, index-like solution among the ties.

Compute the true average drawdown from P with the max over the window, not from the LP's M variables. Net the long and short parts per stock and drop weights with absolute value below 1e-8.

Schedule: ask for enough history that the session count from the first data date is stable, and rebalance when that count modulo 10 is 0. The first decision is the first such date with at least 30 closes. A held stock that leaves the index stays until the next rebalance unless the engine removes it.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review min-drawdown-valle-2019 --match yes` (or `--match no --note "..."`)
