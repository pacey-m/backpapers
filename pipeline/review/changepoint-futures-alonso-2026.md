# Changepoint-Filter Timing on Cross-Asset Futures (`changepoint-futures-alonso-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: When Does a Changepoint Filter Improve Factor Forecasts? (Miquel Noguer Alonso, 2026). https://doi.org/10.5281/zenodo.24958420
- Found by: openalex (`doi:10.5281/zenodo.24958420#changepoint-filter-timing-on-futures-across-asset-classes`); text used: full text (https://zenodo.org/records/24958421/files/Changepoint_Filters_24958421_Rev.pdf), read in memory, references and proofs removed (932 characters)
- One of several strategies in this paper: Changepoint-filter timing on futures across asset classes: Apply the same monthly changepoint forecast and no-trade-band exposure rule (hazard 1/24) to each of ES=F, ZN=F, CL=F, GC=F, ZC=F, 6E=F and 6J=F, scaled so gross exposure stays within 2. The prior variance would need to suit each market, which the paper does not cover.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a monthly changepoint-filter forecast and a no-trade-band exposure rule and trades it on the U.S. value factor. Applying that rule unchanged to futures needs only daily settlement prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.378, annual return: 0.0334, annual vol: None
- Where: Table 1, row BOCPD 24: net Sharpe and annual net mean (3.34%) for the U.S. HML overlay, 1990-2025, gamma = 5, 10 bp cost. This is the same rule on a value factor, not on futures.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, historical forecast comparison); our own choice: Month-end closes of futures as the return series; minimum of 24 monthly returns.
- Rule 2: found in the paper (Section 1, when a new observation belongs to a new segment)
- Rule 3: found in the paper (Section 4, prior specification); our own choice: Same factor-return prior applied to every futures market.
- Rule 4: found in the paper (Section 1, conjugate predictive density)
- Rule 5: found in the paper (Section 2, decision rule)
- Rule 6: found in the paper (Section 4, decision parameters; Section 2, inaction band)
- Rule 7: found in the paper (Section 2, decision rule); our own choice: Exposure path starts at zero at the start of the available window.
- Rule 8: our own choice: Equal one-seventh split across seven futures; the paper trades a single series.

## Notes from extraction to coding
Monthly closes: take the last available close of each calendar month in the window. The decision date is a month-end, so the current month is complete. The first month in a truncated window still has a valid month-end close.

Filter indexing: after the first return, p(1) = 1. For return t >= 2, q(0) = h and q(r) = (1-h)*p(r) for r = 1..t-1. The component of age r is built from returns t-r..t-1. After the update, the posterior age becomes r+1. The next-month forecast after T returns has q(0) = h and q(r) = (1-h)*p_T(r), using the last r returns.

Use math.lgamma for the Student-t density and work in logs or normalise at every step. The Student-t scale is sqrt(b*(1+1/K)/a).

Exposure path: for each month k from the first return onwards, form the forecast for month k+1 from returns 1..k, then update f by the two clips. The value after the last return is the current exposure. The 24-return minimum applies only to whether the market is traded at all; the recursion itself starts at the first return.

A market with missing data gets weight 0, and the other markets keep their 1/7 share. The c = 0.001 is only part of the decision rule; the engine charges actual trading costs separately.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review changepoint-futures-alonso-2026 --match yes` (or `--match no --note "..."`)
