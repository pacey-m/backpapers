# Minimum-Variance Large-Cap Stocks Hedged Against the Market (`minvar-hedged-reddy-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Shifting Efficient Frontiers in Contemporary Stock Markets: Evidence on the Time-Varying Mean–Variance Opportunity Set of the Indian Equity Market, 2005–2026 (B. Amarnath Reddy, Bharat Bhushan Singh, CH V L L Kusuma Kumari, 2026). https://restitutionlawreview.co.uk/index.php/rlr/article/view/446
- Found by: openalex (`title:shifting efficient frontiers in contemporary stock markets evidence on the time varying meanvariance opportunity set of the indian equity market 20052026`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes frontier-based strategies, with minimum-variance portfolios as the risk-reducing ones, and these need only prices. Indian constituents are not available, so the test uses point-in-time S&P 500 stocks and hedges the market exposure with SPY.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Solve the capped-simplex quadratic programme with accelerated projected gradient (FISTA) using numpy only. The step size is 1/(2 * largest eigenvalue of the covariance). Project onto {sum w = 1, 0 <= w <= 0.10} by bisection on the shift tau in clip(v - tau, 0, 0.10). Start from equal weights, and stop when the maximum weight change is below 1e-8 or after 5000 iterations.

Ledoit-Wolf: demean the returns X (T x N) and let S = X'X/T, mu = trace(S)/N, d2 = ||S - mu*I||_F^2 and b2 = min(d2, (1/T^2) * sum_t ||x_t x_t' - S||_F^2). The intensity is b2/d2 and Sigma = (b2/d2)*mu*I + (1 - b2/d2)*S. The sum can be computed efficiently as sum_t (x_t'x_t)^2 - T*||S||_F^2.

SPY may also be a column of the price frame alongside the members; exclude it from the stock selection. Early in 2018 the history starting in 2016 gives only about 104 weeks, which is why 100 returns is the minimum. The universe columns change over time, so pick eligible names from that date's members only.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review minvar-hedged-reddy-2026 --match yes` (or `--match no --note "..."`)
