# Four-Moment Distribution Timing Across Bond, Metal, Energy, Grain and Currency Futures (`distribution-timing-futures-jondeau-2012`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: On the Importance of Time Variability in Higher Moments for Asset Allocation (Éric Jondeau, Michael Rockinger, 2012). https://doi.org/10.1093/jjfinec/nbr006
- Found by: openalex (`doi:10.1093/jjfinec/nbr006#distribution-timing-across-asset-class-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Distribution timing across asset-class futures: Apply the same weekly four-moment utility optimisation, long or short, to a small set of futures from different asset classes (ZN=F Treasuries, GC=F gold, CL=F crude oil, ZC=F corn, 6J=F yen), with the previous-week US 10-year note return replacing SPY's as the common predictor.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The four-moment allocation rule needs only past weekly returns, so it can be run long or short on futures. Treasuries, gold, oil, corn and yen give returns distinct from the main entry's allocation across stock markets.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Weekly closes: group by calendar week and take the last available close. The decision date is the last session of its week, so the current week is complete.
- Returns are ratios of back-adjusted prices.
- Regressions use t = 2..T (one lag), via numpy.linalg.lstsq. Residuals, h, Q and the scenarios cover the same observations. h(1) is the sample variance of the residuals and Q(1) = z'z/n.
- Add 1e-8 to the diagonal of R before Cholesky if needed.
- The objective is concave in w for any g > 0, so the maximum is unique. Solve with deterministic projected gradient ascent (accelerated or with backtracking), starting at w = 0, to a tolerance of about 1e-7 in w, with at most about 5000 iterations. The assets' variances differ widely (ZN against CL), so do not stop too early.
- Exact Euclidean projection onto {|w_i| <= 1, sum|w| <= 2}: w_i = sign(v_i) * min(max(|v_i| - tau, 0), 1), with tau = 0 if this already satisfies the gross limit, otherwise found by bisection so that sum|w| = 2.
- A reasonable step size is 1 / (g * largest eigenvalue of the weighted second-moment matrix of x * 2), with backtracking if the objective falls.
- If any input is NaN or a variance is zero, return all-zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review distribution-timing-futures-jondeau-2012 --match yes` (or `--match no --note "..."`)
