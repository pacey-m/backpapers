# Jump-GARCH Volatility Timing on Bond, Gold, Oil and Euro Futures (`jump-garch-midas-futures-timing-pan-2020`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Macroeconomic fundamentals, jump dynamics and expected volatility (Zhiyuan Pan, Ruijun Bu, Li Liu, Yudong Wang, 2020). https://doi.org/10.1080/14697688.2020.1736317
- Found by: openalex (`doi:10.1080/14697688.2020.1736317#jump-garch-volatility-timing-on-non-equity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Jump-GARCH volatility timing on non-equity futures: Apply the same jump-augmented GARCH-MIDAS variance forecast and mean-variance sizing separately to ZN=F, GC=F, CL=F and 6E=F, long or short according to the sign of each market's trailing mean return, with equal risk budgets and daily rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The jump-augmented variance forecast and volatility-timing rule can be built from daily futures returns, with a price-based long-run component replacing the macro variables. Trading Treasuries, gold, crude oil and the euro long or short keeps it distinct from the equity-index main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Vectorise the grid: loop over time once, with numpy arrays of length equal to the number of valid parameter combinations (7 theta-kappa pairs x 3 alpha x 3 beta x 2 rho x 2 gamma = 252) and a 6-column jump axis. Compute log-densities with a log-sum-exp (subtract the maximum) to avoid underflow. Use Poisson probabilities with math.factorial for n = 0..5, without renormalising the truncation. Floor lambda at 1e-6. Break likelihood ties by taking the first combination in nested order alpha, beta, theta, kappa, rho, gamma.

The first 252 returns of the window only feed tau. The recursion and likelihood start at return number 253. e_{t-1}^2/tau_{t-1} uses the previous day's tau.

Monthly parameters may be cached by (market, previous month-end date). The result must be the same as recomputing from scratch, so the estimation sample is the returns up to that month-end within the last 700 sessions ending at that month-end. If fewer than 700 sessions of history are visible for that older end date, use what is visible. To make this independent of the call date, it is acceptable to limit the estimation sample to the last 650 sessions ending at the previous month-end.

If tau is zero or non-finite, set that market's weight to 0. The 500-return minimum applies to the returns visible on the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review jump-garch-midas-futures-timing-pan-2020 --match yes` (or `--match no --note "..."`)
