# Polynomial-Kernel SVM Timing of the S&P 500 on Technical Indicators (`svm-poly-spy-timing-ozimek-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Regime-conditional Distributional Comparison of Trading Strategies: A GAMLSS/ZAGA Framework Applied to the S&P 500 (Krzysztof Ozimek, 2026). https://doi.org/10.2139/ssrn.7058418
- Found by: ssrn (`doi:10.2139/ssrn.7058418`); text used: full text (https://arxiv.org/pdf/2606.31251), read in memory, references and proofs removed (6,064 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's strategy is a polynomial-kernel support vector regression on seven technical indicators built from S&P 500 daily closes, retrained on a rolling window, so it can be computed from ^GSPC and traded with SPY.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1 Data); our own choice: Trading SPY instead of the index.
- Rule 2: found in the paper (Section 2.2.1 Technical Indicators); our own choice: EMA seeding, and highs and lows taken from closes.
- Rule 3: found in the paper (Section 2.2.1 Technical Indicators)
- Rule 4: found in the paper (Section 2.2 Backtesting Procedure); our own choice: The calendar formula that sets block boundaries.
- Rule 5: found in the paper (Section 2.2.3 Model Inputs Transformation)
- Rule 6: found in the paper (Section 2.2.2 Trading Model); our own choice: C, epsilon and target standardisation.
- Rule 7: found in the paper (Section 2.2.4 Signal Generation); our own choice: Percentile interpolation method.
- Rule 8: found in the paper (Section 2.2.4 Signal Generation); our own choice: Position size of 100% of NAV.

## Notes from extraction to coding
Only numpy, pandas and math are allowed, so solve the SVR dual directly. Minimise 0.5*b'Kb - y'b + eps*sum|b| subject to sum(b) = 0 and |b_i| <= C, where b = alpha - alpha*. Use SMO-style pairwise updates (b_i += d, b_j -= d). The objective in d is piecewise quadratic, with breakpoints at d = -b_i and d = b_j, and d is bounded by the box. Alternatively, use the libsvm 2n-variable form with maximal-violating-pair selection. Stop at a KKT violation below 1e-3, with a fixed iteration cap and deterministic tie-breaking. The intercept and the target unscaling shift or rescale forecasts and thresholds alike, so they do not change the signal, as long as both use the same model.

Cache the fitted model by block number. The cache must give the same result as refitting from scratch, so always derive the training window from the block's first session in the history, never from the call date. The history of about 700 sessions is ample for 160 training rows, up to 40 block sessions and indicator warm-up. Start the recursive indicators (EMA, RSI) at a fixed offset, for example 150 sessions before the first training row, so results do not depend on the history length.

Weekday count: np.busday_count('2002-01-02', D). If max equals min for an indicator, set that column to 0. If highest equals lowest close over 14 sessions, set fast %K and %R to 0.5. Return the target weight every day, including unchanged ones.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review svm-poly-spy-timing-ozimek-2026 --match yes` (or `--match no --note "..."`)
