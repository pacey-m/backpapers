# Principal Alpha Portfolios: Momentum Cross-Predictability across Futures (`principal-alpha-futures-kelly-2023`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Principal Portfolios (Bryan Kelly, Semyon Malamud, Lasse Heje Pedersen, 2023). https://doi.org/10.1111/jofi.13199
- Found by: openalex (`doi:10.1111/jofi.13199#principal-alpha-portfolios-on-futures`); text used: full text (https://research-api.cbs.dk/ws/files/86261459/kelly_et_al_principal_portfolios_publishersversion.pdf), read in memory, references and proofs removed (4,063 characters)
- One of several strategies in this paper: Principal alpha portfolios on futures: Same futures, 20-day momentum ranks and monthly rebalancing, but trade the equal-weighted top three principal alpha portfolios from the antisymmetric part of the prediction matrix (positions x(S·y) reversed pairwise, L = x y' - y x'), which are neutral to the own-signal momentum factor.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines principal alpha portfolios, evaluates the equal-weighted top three with a 20-day momentum signal, and says it applies the method to a futures sample. It can be tested on CME futures, although the training window must be much shorter than the authors'.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section V.A, Extended Momentum Analysis, p. 378); our own choice: the set of 39 CME futures and the complete-history requirement
- Rule 2: found in the paper (Footnote 2, p. 354); our own choice: 60-session volatility estimator and dividing each 20-session return by it
- Rule 3: found in the paper (Section V.A, p. 373); our own choice: volatility scaling applied before ranking
- Rule 4: found in the paper (Section V.A, p. 373)
- Rule 5: found in the paper (Footnote 20, p. 373); our own choice: volatility scaling of the returns and 30 periods
- Rule 6: found in the paper (Section V.A, p. 373); our own choice: 30 periods instead of 120
- Rule 7: found in the paper (Section V.A, p. 374)
- Rule 8: found in the paper (Section II.C, p. 365)
- Rule 9: found in the paper (Figure 3 caption, p. 377)
- Rule 10: our own choice: conversion to notional weights and gross exposure of 2

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules lag each training signal one session before its own return period, while the latest training return ends at decision date t. The paper's buffer separates the training sample from the forecast window. Instead, end training returns at t-1 and measure each signal at its return period's start, with no within-pair gap. (the paper: "extra one-day buffer between the last day in the training sample and the")

## Notes from extraction to coding
Daily returns come from the back-adjusted closes. Session offsets count rows of the price frame, with t the last row. Training pair k uses the signal at row t-1-20k and the return from that row to row t-1-20k+20, with no gap inside the pair; the only gap is row t-1 to row t, after the last training return.

The data needed reaches back to about t-661 (signal date t-601 plus 60 sessions of volatility), so include a market only if it has prices over that whole span; forward-fill isolated missing days first. If fewer than 10 markets qualify, or sigma is zero or NaN for a market, exclude it, and hold nothing if there are too few.

Use np.linalg.svd(A). Singular values appear in pairs, so take right singular vectors at indices 0, 2 and 4 and compute y = A @ x / lambda. L_j does not depend on the rotation chosen within a pair, so the result is deterministic. Skip a pair whose lambda is numerically zero. Check the sign: y' A x must be positive. The weight vector is w' = S' L, that is (S.x) y - (S.y) x.

Break rank ties with average ranks. If the sum of |h| is zero, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review principal-alpha-futures-kelly-2023 --match yes` (or `--match no --note "..."`)
