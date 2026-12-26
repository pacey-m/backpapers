# Ridge-Regression Return Forecasts in a Volatility-Capped ETF Optimiser (`ridgealpha-wallberg-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Simple Portfolios that Deliver Consistent Decent Returns (Oskar Edén Wallberg, Alexander Karolin, 2026). https://arxiv.org/abs/2610.36491
- Found by: arxiv (`arxiv:2610.36491#ridge-regression-return-forecasts-in-markowitz`); text used: arXiv HTML (https://arxiv.org/html/2610.36491), references and proofs removed (19,089 characters)
- One of several strategies in this paper: Ridge-regression return forecasts in Markowitz: Each month, a ridge regression per ETF forecasts the next 21-day return from 1-month reversal, 12-to-1-month momentum and 3-to-1-year reversal, using a rolling one-year training window. The forecasts drive the same long-only, 8% volatility-capped optimiser over the paper's multi-asset ETF universe.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The ridge forecasts use only past ETF prices, and their signal (a fitted mix of short-term reversal, momentum and long-term reversal) differs from a plain one-month momentum or risk-based entry. The long-term reversal window has to be shortened to fit the engine's price history.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Only numpy, pandas and math are available, so solve the convex problem yourself and deterministically.

Solver: ADMM or Dykstra-style projected (sub)gradient works. The bounds are lo = max(0, w_pre - 0.05) and hi = min(0.10, w_pre + 0.05), with the drifted-holding exception (make sure hi >= lo). The other constraints are sum(w) <= 1, the L1 ball of radius 0.10 around w_pre, and the ellipsoid w'Sigma w <= 0.0064. ADMM with one auxiliary copy per constraint set and soft-thresholding for the cost term is suitable. Use a fixed starting point, iteration cap and tolerance. Afterwards clip to the bounds, shrink the trade toward w_pre if its L1 norm exceeds 0.10, and apply the final volatility and sum scaling. Set weights below 1e-6 to 0.

w_pre should be the actual drifted holdings if the engine exposes them. Otherwise, take the previous target weights and drift them by each ETF's price return since then, with cash unchanged, then renormalise by the resulting NAV.

Return targets every month, not 'no change'. If an asset has a missing close inside the 673-session window, forward-fill isolated gaps. Do not fill before its listing date.

If fewer than 10 ETFs are eligible, stay in cash.

The 252 training rows overlap in their 21-session targets; this is intended.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ridgealpha-wallberg-2026 --match yes` (or `--match no --note "..."`)
