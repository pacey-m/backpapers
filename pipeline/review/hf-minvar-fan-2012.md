# Gross-Exposure-Constrained Minimum Variance with Intraday Covariance (`hf-minvar-fan-2012`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Vast Volatility Matrix Estimation Using High-Frequency Data for Portfolio Selection (Jianqing Fan, Yingying Li, Ke Yu, 2012). https://doi.org/10.1080/01621459.2012.656041
- Found by: openalex (`doi:10.1080/01621459.2012.656041`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's idea, a minimum-risk portfolio with a gross-exposure limit built from a covariance matrix of high-frequency returns, can be tested with the engine's intraday bars for liquid ETFs. Only the abstract is available, and the universe is changed, so it is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 15-minute bars with a single decision time of "close-15". Group bars by session date and drop the current date. On early-close days a session has fewer bars; use whatever bars it has. A missing bar within a session gets a forward-filled close (before the first available bar, zero return).

Solver: deterministic accelerated projected gradient (FISTA) on w'Sw with step 1/(2*lambda_max), starting from equal weights, up to about 5000 iterations or until the largest weight change is below 1e-9. Rescaling S (for example by its mean diagonal) helps numerics.

Projection of x onto {sum w = 1, sum|w| <= c}, with c = 1.6:
1. Set y = x - (sum(x) - 1)/n. If sum|y| <= c, return y.
2. Otherwise return w = max(x - a, 0) - max(b - x, 0), where a solves sum max(x - a, 0) = (1 + c)/2 and b solves sum max(b - x, 0) = (c - 1)/2. Find both by sorting or bisection.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hf-minvar-fan-2012 --match yes` (or `--match no --note "..."`)
