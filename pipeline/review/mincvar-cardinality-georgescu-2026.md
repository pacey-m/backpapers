# Ten-Stock Minimum-CVaR Portfolio from Volatility-Filtered Scenarios (`mincvar-cardinality-georgescu-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Asymmetric Tail Dependence and Metaheuristic Portfolio Optimisation: An R-Vine Copula Scenario Approach with Cardinality Constraints (Irina Alexandra Georgescu, Jani Kinnunen, 2026). https://doi.org/10.3390/sym0004734940
- Found by: openalex (`doi:10.3390/sym0004734940`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's portfolio problem (cardinality-constrained minimum risk on large US stocks) needs only daily closes. The vine copula and metaheuristic layers can be replaced by simpler deterministic proxies, especially as the abstract reports that they do not significantly change performance.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Projection onto {lo <= w <= hi, sum w = 1}: clip(v - tau, lo, hi), with tau found by bisection (about 60 iterations).

Subgradient descent: start from equal weights and run 1000 iterations. The gradient is minus the mean scenario return vector over the 25 worst-loss scenarios for the current w. Divide it by its Euclidean norm, use step size 0.05/sqrt(k), project after each step, and return the iterate with the lowest CVaR seen, not the last one. Use a stable sort for tail scenarios and for weight ranking (ties broken by ticker).

In step 1, if there are fewer than 5 candidates the 0.20 cap is infeasible; this only matters in the cash case (fewer than 10 eligible). If var(e) is zero or not finite for a stock, drop it from the eligible set.

Handle the first decision by checking whether any position is currently held. Quarter-end is a decision date whose month is 3, 6, 9 or 12. A held stock that leaves the index is left as it is until the next quarterly rebalance, unless the engine requires it to be closed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review mincvar-cardinality-georgescu-2026 --match yes` (or `--match no --note "..."`)
