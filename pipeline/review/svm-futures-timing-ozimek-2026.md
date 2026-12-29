# Polynomial SVM Indicator Timing on Cross-Asset Futures (`svm-futures-timing-ozimek-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Regime-conditional Distributional Comparison of Trading Strategies: A GAMLSS/ZAGA Framework Applied to the S&P 500 (Krzysztof Ozimek, 2026). https://doi.org/10.2139/ssrn.7058418
- Found by: ssrn (`doi:10.2139/ssrn.7058418#polynomial-svm-timing-on-cross-asset-futures`); text used: full text (https://arxiv.org/pdf/2606.31251), read in memory, references and proofs removed (6,064 characters)
- One of several strategies in this paper: Polynomial SVM timing on cross-asset futures: The same indicator-based SVM regression (160-session training, 40-session blocks, 40th/60th percentile long/short/cash signal) applied separately to ZN=F, GC=F, CL=F, 6E=F and ZC=F, with equal notional per market and daily rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests its indicator-based polynomial SVM rule only on the S&P 500. Applying that rule unchanged to other futures markets counts as the authors' rule, and it needs only daily closes and a 160-session training window.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1); our own choice: The five futures markets and the equal 20% slices; the paper uses only the S&P 500.
- Rule 2: found in the paper (Section 2.2.1)
- Rule 3: found in the paper (Section 2.2.1); our own choice: EMA alpha and seeding.
- Rule 4: found in the paper (Section 2.2.1); our own choice: Simple averages and closes-only high and low.
- Rule 5: found in the paper (Section 2.2.1); our own choice: Wilder smoothing and closes-only high and low.
- Rule 6: found in the paper (Section 2.1 (log returns) and Section 2.2.1 (lag)); our own choice: Dropping observations with a zero or negative price.
- Rule 7: found in the paper (Section 2.2); our own choice: Anchor of the block grid at the first session of 2018.
- Rule 8: found in the paper (Section 2.2.3); our own choice: No clipping of later values.
- Rule 9: found in the paper (Section 2.2.2); our own choice: C, epsilon and standardisation.
- Rule 10: found in the paper (Section 2.2.4); our own choice: Percentile interpolation method.
- Rule 11: found in the paper (Section 2.2.4)
- Rule 12: found in the paper (Section 2.2.4); our own choice: Equal 20% notional per market.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules train the SVM on simple daily returns and call this our choice. Section 2.1 defines daily returns as log returns, ln(P_t/P_{t-1}), and the model predicts them. The target should be the log return, with an explicit fallback only where a price is non-positive (CL, April 2020). (the paper: "Daily log returns are computed as 𝑟𝑡 = ln(𝑃𝑡/𝑃𝑡−1).")

## Notes from extraction to coding
Blocks: the history window slides (at most about 700 sessions), so do not count blocks from the start of the data passed in. Compute each date's NYSE session ordinal relative to the first session of 2018 (2018-01-02) from a deterministic calendar: weekdays minus NYSE holidays, including Good Friday, Juneteenth from 2022 and the one-off closures 2018-12-05 and 2025-01-09. Block index = floor(ordinal / 40). On decision date d, the relevant block is the one containing the session after d. The training targets are the 160 sessions ending just before that block's first session, so the first decision of a block (made on the last day of the previous block) uses targets through d.

Refitting the same block on each day is deterministic. It may be cached by (market, block start date), but the result must not depend on the cache. Indicator recursions (EMA, Wilder) should start far enough before the training window, using all history available. To keep results independent of where the sliding window starts, you can use a fixed warm-up of, say, 250 sessions before the first training input.

Target: np.log(P_t / P_{t-1}), only where both prices are strictly positive. Otherwise drop that (input, target) pair from the 160-session window without extending the window. Such dropped pairs do not make the market ineligible.

SVR dual: minimise 0.5*b'Kb - y'b + eps*sum|b|, subject to -C <= b <= C and sum(b) = 0, with prediction K b + bias. Solve with deterministic SMO-style pairwise updates or ADMM to a tolerance of about 1e-3 (as in libsvm). The bias comes from the KKT conditions on free support vectors, or the midpoint of the feasible interval if there are none.

Back-adjusted prices: price-unit indicators are min-max rescaled within each window, so their level does not matter. Guard against zero denominators (highest close equal to lowest, max equal to min, zero standard deviation, zero average gain plus loss in RSI) by using a neutral value. If a market does not yet have the full 160-session training window plus indicator history, or its current indicators are not finite, set its weight to 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review svm-futures-timing-ozimek-2026 --match yes` (or `--match no --note "..."`)
