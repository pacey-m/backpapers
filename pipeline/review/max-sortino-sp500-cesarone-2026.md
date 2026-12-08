# Maximum Sortino Ratio Portfolio of S&P 500 Stocks (`max-sortino-sp500-cesarone-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Semivariance and Semivolatility in Portfolio Selection: A Unified Framework for Downside-Risk Portfolio Models (Francesco Cesarone, Massimiliano Corradini, Nicolò Giunta, 2026). https://arxiv.org/abs/2611.32638
- Found by: arxiv (`arxiv:2611.32638#max-sortino-ratio-maxsortino0`); text used: arXiv HTML (https://arxiv.org/html/2611.32638)
- One of several strategies in this paper: Max Sortino ratio (MaxSortino0): Long-only portfolio of S&P 500 stocks that maximises in-sample mean daily return divided by below-zero semideviation over the past ~2 years, rebalanced monthly. It produces a concentrated, return-chasing (momentum-like) portfolio of a handful of stocks.
- Model: claude-opus-5-5
- Decision: replicate. The MaxSortino0 portfolio needs only past daily returns of stocks, so it can be built on point-in-time S&P 500 members. Its concentrated, return-chasing holdings make it distinct from the library's most-diversified and minimum-semivariance entries for this paper.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.855, annual return: 0.1923, annual vol: 0.2248
- Where: Table 4 (DowJones dataset), row MaxSortino0: net of 50 bps costs, 504-day window, 21-day rebalancing. The Nasdaq100 counterpart in Table 5 reports Sharpe 0.803, return 20.15%, vol 25.11%.

## Notes from extraction to coding
Solve min f(y) = mean((R y)_-^2), where R is the 500 x K return matrix of the candidates, over the set {y >= 0, mu'y = 1}.

Gradient: g = -2/T * R' * max(-R y, 0).

Projection onto the feasible set: y(lambda) = max(v - lambda*mu, 0). Find lambda by bisection so that mu'y(lambda) = 1; mu'y(lambda) is non-increasing in lambda. Bracket lambda first by expanding the interval.

Start from y0 = 1/(mu'1) * 1 if mu'1 > 0. Otherwise put all weight on the candidate with the largest mu_i, with y = 1/mu_i.

Use step size 1/L with L = 2/T * largest eigenvalue of R'R, or a backtracking line search. Run 2000-5000 iterations, or stop when the relative change in f falls below 1e-12.

Candidates with mu_i <= 0 may receive weight; that is allowed (they hedge downside). Keep the code deterministic: break ranking ties by ticker. Use only stocks with no NaN in the 501-close window. On the first decision with insufficient history, return no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review max-sortino-sp500-cesarone-2026 --match yes` (or `--match no --note "..."`)
