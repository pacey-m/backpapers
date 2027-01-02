# Beta-Tilted Single-Index Score 130/30 with Forecast-Band Rebalancing (Three per Sector) (`beta-tilted-score-13030-varner-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Interpretable Allocation and Model-Predictive Rebalancing of Equity Portfolios, Tested on Real and Synthetic Markets (Jeffrey D. Varner, 2026). https://arxiv.org/abs/2611.03022
- Found by: arxiv (`arxiv:2611.03022`); text used: full text (https://arxiv.org/html/2611.03022), read in memory, references and proofs removed (11,068 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The score, sector selection, allocation limits and re-plan triggers are defined in full and need only US stock prices, SPY and an industry code. No single combination is named as the main one, so I take the first selection rule defined (three per sector) in the paper's own 130/30 long-short weighting, with the market hedge off.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Methods, data paragraph); our own choice: Point-in-time S&P 500 members instead of the author's fixed 373 names; 252-return eligibility minimum.
- Rule 2: found in the paper (Section 3, Methods, data paragraph); our own choice: The SIC-to-sector mapping is ours.
- Rule 3: found in the paper (Section 3.1, Eq. 4); our own choice: The calibration-window prior is omitted and the fit starts from our available history.
- Rule 4: found in the paper (Section 3.1, Eq. 5)
- Rule 5: found in the paper (Section 3.1, Eq. 6)
- Rule 6: found in the paper (Section 3.3, picks of the basket)
- Rule 7: found in the paper (Section 3.2, 130/30 long-short rule)
- Rule 8: found in the paper (Section 3.2, 130/30 long-short rule); our own choice: Choosing the 130/30 weighting and hedge off among the tested versions.
- Rule 9: found in the paper (Section 3.2, volatility cap; Section 3.3, Eq. 9)
- Rule 10: found in the paper (Section 3.2, end of the allocation subsection and Algorithm 1)
- Rule 11: found in the paper (Section 3.3, Eqs. 10 and 11); our own choice: Single seed 5660; cash grows at zero in the forecast.
- Rule 12: found in the paper (Section 3.3, triggers)
- Rule 13: found in the paper (Section 3.3, drawdown trigger and picks); our own choice: The set of names is read as long picks plus short candidates.
- Rule 14: found in the paper (Section 3, Methods, timing); our own choice: Fill at the next close instead of the next open.

## Notes from extraction to coding
State: the pick date, the current picks and short candidates, the target weights, the forecast arrays, tau, the wealth record and its peak must persist between daily calls. Keep them deterministic, for example by replaying forward from the first decision date, and reset if called out of order. The first decision is the first session of the backtest.

Wealth record: start at 1. After a re-plan on day t0 the old book is still held from t0 to the close of t0+1, and the new shares apply from that close. Between re-plans shares are fixed, so wealth = cash + sum of shares times price. The band compares W(t0+tau) with muW(tau), where muW was built from W(t0).

Estimates: compute the weighted regressions vectorised over the available returns, and skip days where the stock or SPY is missing. Initialise the EMAs with the first observation (pandas ewm, adjust=False). The 63-session half-life variance of SPY is the weighted population variance. Use ddof=1 for the residual covariance and for sdW. A stock in the allocation needs its 126 residuals; fill a rare gap with zero residual. Sigma is in (per year)^2 growth units, so annualised variance = w' Sigma w / 252.

Optimiser: the problem is convex and always feasible (small x satisfies every limit). A log-barrier Newton method in numpy over at most about 66 variables works; start from a small strictly feasible point such as x_i = 0.001, scaled down if the volatility cap needs it. Dividing all gamma weights by their sum leaves the solution unchanged and helps conditioning.

Forecast: add a tiny diagonal (1e-12) before the Cholesky factorisation of Sigma/252^2.

Missing data: drop members without a price on the day from picks. A held stock that stops trading or leaves the index stays as the engine handles it until the next re-plan, which sells it.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review beta-tilted-score-13030-varner-2026 --match yes` (or `--match no --note "..."`)
