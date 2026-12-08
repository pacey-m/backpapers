# Graph-Embedded Downside Nested Clustered Optimization (12 Multi-Asset ETFs) (`graph-downside-nco-supriadi-2026`)

- Outcome: **failed** on 2026-12-08 (AI-generated, unverified)
- Paper: Dynamic Spatio-Temporal Graph Attention Networks with Nested Clustered Optimization for Multi-Asset Portfolios (Supriadi, 2026). https://arxiv.org/abs/2611.19903
- Found by: arxiv (`arxiv:2611.19903`); text used: arXiv HTML (https://arxiv.org/html/2611.19903)
- Model: claude-opus-5-5
- Decision: replicate. The paper's allocation framework (correlation-graph clustering, downside nested clustered optimisation, turnover smoothing) runs on monthly ETF prices from Yahoo, so it can be tested. The trained graph attention network cannot be run in the engine, so it is replaced by a deterministic graph-propagated correlation embedding, and Bitcoin is dropped because crypto cannot be mixed with ETFs. Confidence is therefore low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.3, annual return: 0.0532, annual vol: 0.0661
- Where: Table I, row 'Proposed ST-GAT-NCO': excess Sharpe over a 3.5% risk-free rate, CAGR and annualised volatility over the January 2020 to January 2026 walk-forward period, net of 10 bps costs, 13 assets including BTC.

## Notes from extraction to coding
Implement Ward linkage yourself in numpy using the Lance-Williams update on squared distances (treat D as the input distances, as scipy would). Build the full tree, then cut it into 2, 3 or 4 clusters. Silhouette: for each point, a = mean distance to the other members of its own cluster (s = 0 for a singleton cluster), b = the minimum over other clusters of the mean distance to that cluster's members. Solve the Stage 1 simplex QP by projected gradient: step = 1 / (largest eigenvalue of S_m), start from equal weights, 2000 iterations, using the standard sort-based Euclidean projection onto the simplex. Solve the Stage 2 QP the same way, projecting onto {sum = 1, 0.10 <= v <= 0.60} by bisection on the shift theta with v = clip(x - theta, 0.10, 0.60); start from equal weights; step = 1 / (largest eigenvalue of S_cl + 1e-12). If an eigenvalue is zero, use step = 1. Keep the previous month's final target in strategy state for the smoothing; if the strategy cannot keep state, recompute the chain from the history, or fall back to the current holdings' weights. The first decision needs 25 month-end closes, so the backtest starts about 2 years after data begins (all tickers have long histories). Use the month-end close of the current decision date as the last price.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review graph-downside-nco-supriadi-2026 --match yes` (or `--match no --note "..."`)
