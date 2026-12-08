# Minimum Below-Zero Semivariance Portfolio of S&P 500 Stocks (`min-semivar-below-zero-sp500-cesarone-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Semivariance and Semivolatility in Portfolio Selection: A Unified Framework for Downside-Risk Portfolio Models (Francesco Cesarone, Massimiliano Corradini, Nicolò Giunta, 2026). https://arxiv.org/abs/2611.32638
- Found by: arxiv (`arxiv:2611.32638#minimum-below-zero-semivariance-msv0`); text used: arXiv HTML (https://arxiv.org/html/2611.32638)
- One of several strategies in this paper: Minimum below-zero semivariance (MSV0): Long-only portfolio of S&P 500 stocks that minimises the in-sample semivariance of daily portfolio returns below zero over the past ~2 years, rebalanced monthly. It is a low-volatility, defensive tilt.
- Model: claude-opus-5-5
- Decision: replicate. The minimum below-zero semivariance portfolio needs only daily closing prices of the stocks in the universe, so it can be built on the point-in-time S&P 500 members with a simple projected-gradient optimiser. It is a defensive minimum-risk portfolio, which differs from the main entry's diversification-ratio (MDP) portfolio.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.88, annual return: 0.1242, annual vol: 0.1412
- Where: Table 5 (Nasdaq100 dataset), row MSV0, out of sample net of 50 bps costs, 504-day learning window, 21-day holding period. On the DowJones dataset (Table 4) the same strategy has a Sharpe ratio of 0.787.

## Notes from extraction to coding
The simplex projection should use the standard sort-based algorithm: sort v in descending order, find rho, then theta = (cumsum[rho] - 1)/(rho + 1), and x = max(v - theta, 0). Compute the largest singular value once per rebalance with np.linalg.norm(R, 2). If fewer than 2 stocks are eligible, or the result contains NaN, fall back to equal weights over the eligible stocks. If fewer than 505 sessions of history are available, which can happen at the very first decisions, return no position (empty weights) until enough history exists. The weights must sum to exactly 1, so gross exposure is 1.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 505 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review min-semivar-below-zero-sp500-cesarone-2026 --match yes` (or `--match no --note "..."`)
