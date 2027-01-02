# Copula Pairs Trading of Bitcoin-Cointegrated Coins (`copula-pairs-tadi-2025`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Copula-Based Trading of Cointegrated Cryptocurrency Pairs (Masood Tadi, Jiří Witzany, 2025). https://arxiv.org/abs/2305.06961
- Found by: arxiv (`arxiv:2305.06961`); text used: full text (https://arxiv.org/html/2305.06961), read in memory, references and proofs removed (6,525 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and back-tests a full crypto pairs-trading rule that can be computed from hourly closes, but intraday data covers only BTC, ETH and LTC of its 20 coins, so the copy is loose. The 2025 journal year and journal name come from my own knowledge, not from the supplied text, and should be checked.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.97, annual return: 0.371, annual vol: 0.382
- Where: Table VI, Pairs Trading with EG Test, column alpha1 = 0.10: annualised Sharpe, return and standard deviation, after fees, on 20 Binance USDT-margined futures, January 2021 to January 2023.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Cryptocurrency Exchange and Data Source); our own choice: Only BTC, ETH and LTC are used; decision times are every full UTC hour.
- Rule 2: found in the paper (Section 3, formation and trading periods); our own choice: The Friday 00:00 UTC week boundary.
- Rule 3: found in the paper (Section 5, Implementation Methodology); our own choice: Regression without intercept.
- Rule 4: found in the paper (Section 6, Empirical Results); our own choice: One lagged difference and the plain Dickey-Fuller critical value.
- Rule 5: found in the paper (Section 6, Empirical Results; Section 5 for the ranking); our own choice: Kendall's tau computed on price levels.
- Rule 6: found in the paper (Section 5, marginals)
- Rule 7: found in the paper (Section 5, copula selection; Table V); our own choice: Which families are rotated.
- Rule 8: found in the paper (Section 5, trading period)
- Rule 9: found in the paper (Section 6, discussion of Table VI; Table III); our own choice: Reversal on an opposite signal and re-entry within the week.
- Rule 10: found in the paper (Section 5, trading rules, Tables III and IV)
- Rule 11: found in the paper (Section 6, position sizing); our own choice: The larger leg is exactly 100% of current NAV.
- Rule 12: our own choice: Closing all positions at the end of each trading week.

## Notes from extraction to coding
Decision times are "01:00" to "23:00" and "close", with 60-minute bars. Use only bars completed at the decision time. Forward-fill a missing hourly bar, and skip a week if more than 5% of its formation bars are missing.

Trading week: the model is fitted on data up to Thursday 24:00 UTC. At that decision, return zero weights for all instruments. The first signal of the new week is Friday 01:00. Cache the fit by week so that it is estimated once and stays deterministic. Read the position state from the signs of the current holdings; return 'no change' when there is no signal.

ADF regression: dx_t = b*x_{t-1} + g*dx_{t-1} + e, with x = S - mean(S) and no constant.

Marginals: the Gaussian fit is closed form. Fit Student-t and Cauchy by a deterministic optimiser (for example Nelder-Mead written in numpy, or EM iterations) started at the median and a robust scale. Standardise the spreads before fitting. The Student-t CDF needs a regularised incomplete beta function (continued fraction). Clip u to [1e-6, 1-1e-6].

Copulas: AIC = 2k - 2 logL. Suggested bounds (close to R VineCopula): Gaussian rho in [-0.999, 0.999]; Student-t rho likewise, nu in [2.01, 30]; Clayton theta in [1e-4, 28]; Gumbel [1, 17]; Frank [-35, 35] excluding 0; Joe [1, 30]; BB1 theta in [1e-4, 7], delta in [1, 7]; BB6 theta in [1, 6], delta in [1, 8]; BB7 theta in [1, 6], delta in [1e-4, 75]; BB8 theta in [1, 8], delta in [1e-4, 1]; Tawn theta in [1, 20], asymmetry in [0, 1].

Tawn: C(u1,u2) = (u1*u2)^A(w) with w = ln(u2)/ln(u1*u2) and A(t) = (1-p1)(1-t) + (1-p2)t + [(p1(1-t))^theta + (p2 t)^theta]^(1/theta). The two types fix p1 = 1 or p2 = 1 and estimate the other. The paper's own table of these functions has typos, so do not copy it.

Rotations: use the standard density rotations, c90(u1,u2) = c(1-u1,u2), c180 = c(1-u1,1-u2), c270 = c(u1,1-u2), and derive h1|2 and h2|1 consistently. Check that each h-function lies in [0,1] and increases in its own argument.

Densities for the BB and Tawn families may be obtained analytically or by careful numerical differentiation of the analytic h-function. Drop a candidate whose likelihood is not finite.

Kendall's tau is computed on formation price levels (our choice); it only decides the S1/S2 labels.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review copula-pairs-tadi-2025 --match yes` (or `--match no --note "..."`)
