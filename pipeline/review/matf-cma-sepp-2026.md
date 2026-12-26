# Factor-Consistent Strategic Allocation from Multi-Asset Tradable Factors (`matf-cma-sepp-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Capital Market Assumptions and Strategic Asset Allocation Using Multi-Asset Tradable Factors (Artur Sepp, Emilie H. Hansen, Mika A. Kastenholz, 2026). https://doi.org/10.3905/jpm.2026.108
- Found by: openalex (`doi:10.3905/jpm.2026.108`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract's core idea (expected returns and covariance both derived from one set of tradable factor loadings, then optimised for a balanced mandate) can be tested with daily ETF prices. The paper's provider forecasts, admitted alpha and exact factor model are unavailable, so this is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
If fewer than 521 sessions are available, or any price among the sampled points is missing, return no change (or all zeros before the first allocation). Solver: projected gradient ascent with step 1/(g * largest eigenvalue of Sigma), a fixed 2000 iterations, starting from equal weights (1/11). Project onto {0 <= w <= 0.25, sum w = 1} by bisecting on the shift tau in clip(v - tau, 0, 0.25). Bisect log10(g) between -2 and 4 for about 40 steps and keep the feasible (volatility <= 0.10) end. Use np.linalg.lstsq for the regressions. Factor assets such as SPY, IEF, TIP, HYG and DBC fit almost exactly, so near-zero residual variance is expected. SHY's weight is always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review matf-cma-sepp-2026 --match yes` (or `--match no --note "..."`)
