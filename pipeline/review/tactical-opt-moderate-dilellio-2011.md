# Quarterly Return-Minus-Volatility Optimisation Across Asset Classes (Moderate) (`tactical-opt-moderate-dilellio-2011`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: ETF trading strategies to enhance client wealth maximization (James A. DiLellio, Darrol J. Stanley, 2011). https://doi.org/10.61190/fsr.v20i2.4698
- Found by: openalex (`doi:10.61190/fsr.v20i2.4698#tactical-optimization-moderate`); text used: full text (https://openjournals.libs.uga.edu/fsr/article/download/4698/3666), read in memory, references and proofs removed (3,034 characters)
- One of several strategies in this paper: Tactical Optimization (Moderate): Quarterly optimisation over multi-asset and sector ETFs (including a short S&P 500 position), maximising expected return minus the standard deviation of daily returns with equal weight on each, with weights capped at 15% and candidates required to have six months of history and correlation below 80%. The paper does not give the estimation window or the exact candidate list.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state the objective, weight cap, eligibility screens and quarterly rebalancing, and report the result, so it can be built from ETF daily closes. It is graded low because the estimation window, the exact candidate list and the handling of correlated pairs are not given; it differs from the sector rotation entry in assets, method and holding period.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 4, Tactical Optimization-Moderate, 2004-2008: Sharpe 0.139 and cumulative net return 46.0%. Footnote 3 says the Sharpe ratio is not annualised, and no annual return or volatility is given, so no figure is entered.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Appendix, section 11 (benchmark) and section 10 (category list)); our own choice: Using the benchmark's category list as the candidate set; the list order; shorting SPY for the short candidate.
- Rule 2: found in the paper (Appendix, section 10); our own choice: Calendar quarter-ends.
- Rule 3: found in the paper (Appendix, section 10); our own choice: 126 sessions as six months and as the estimation window.
- Rule 4: found in the paper (Appendix, section 10); our own choice: Greedy selection in list order, signed correlation, 126-session window.
- Rule 5: found in the paper (Appendix, section 10); our own choice: The window length and use of the sample covariance.
- Rule 6: found in the paper (Appendix, section 11); our own choice: Units: total price change over the window against daily standard deviation, without rescaling.
- Rule 7: found in the paper (Appendix, section 10); our own choice: Lower bound of zero, weights summing to 100%, cash when fewer than seven are eligible.
- Rule 8: found in the paper (Table 2, benchmark components of the 19-component benchmark); our own choice: Taking the short through SPY as listed in the appendix, netting long and short SPY weights, and holding targets until the next quarter.

## Notes from extraction to coding
Use rebalance M and return 'no change' unless the decision month is 3, 6, 9 or 12. If the very first call is not at a quarter-end and nothing is held, form the portfolio from data up to the most recent quarter-end session in the history, so the result matches what would have been held.

Returns are simple daily returns of adjusted closes. Build the short candidate (call it SHORT_SPY) as -1 times SPY's daily returns, with total price change -(SPY[t]/SPY[t-126] - 1). All 17 tickers predate 2016, so eligibility by history is always met after warm-up. Require 127 non-missing closes.

The optimisation is concave (linear term minus a norm) over a capped simplex, so solve it with numpy only. Use projected gradient ascent with a backtracking line search, starting from equal weights over the kept set. Project onto {0 <= w <= 0.15, sum w = min(1, 0.15*n)} by bisection on a shift: w = clip(v - tau, 0, 0.15). The gradient is R - Cov w / sqrt(w' Cov w + 1e-16). The gradient is small (order 0.1), so start with a large step (for example 10), halve it until the objective improves, and stop when the improvement is below 1e-12 or after about 2000 iterations.

If n*0.15 <= 1, set every kept weight to 0.15 without optimising. Finally, map the weights to tickers, set SPY = w_SPY - w_SHORT_SPY (a dropped candidate counts as 0), and give all other tickers their weight or 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tactical-opt-moderate-dilellio-2011 --match yes` (or `--match no --note "..."`)
