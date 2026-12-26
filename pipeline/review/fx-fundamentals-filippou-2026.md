# Volatility-Conditioned Currency Carry (Flight to Fundamentals) (`fx-fundamentals-filippou-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Economic Fundamentals and Short-Run Exchange Rate Prediction: A Machine-Learning Perspective (Ilias Filippou, David E. Rapach, Mark Taylor, Guofu Zhou, 2026). https://doi.org/10.1017/s0022109026103391
- Found by: openalex (`doi:10.1017/s0022109026103391`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/CDC0098EA9A18DB84D02F84899711227/S0022109026103391a.pdf/div-class-title-economic-fundamentals-and-short-run-exchange-rate-prediction-a-machine-learning-perspective-div.pdf), read in memory, references and proofs removed (12,324 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The full machine-learning model needs macro, yield, equity-valuation and uncertainty data we lack. Its central finding (the carry signal weakens and reverses as FX volatility spikes) and its currency portfolio can be tested with daily G10 rates and rate differentials.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.97, annual return: 0.1289, annual vol: 0.133
- Where: Table 3, Panel A (1995:01-2020:09 out of sample), ML-Opt portfolio with the baseline elastic net forecast: mean-variance, risk aversion 5, weights within +/-0.5, excess returns.

## Notes from extraction to coding
Check the sign convention of the engine's rate difference. d_i must be foreign rate minus USD rate, so for USD_JPY and the other USD_xxx pairs it is the negative of (base minus quote). If any currency has a missing rate or price history, drop it from that month's calculation and give it zero weight. Use the sample standard deviation (ddof=1). If a standard deviation is zero, set the corresponding z or q to 0. The AR(1) residual series has one fewer observation than the monthly series, so q_i is computed over the months that have a correlation residual. Solve the box-constrained problem by cyclic coordinate descent from zero: w_i = clip((mu_i - 5 * sum_{j != i} Cov_ij w_j) / (5 * Cov_ii), -0.5, 0.5). Iterate until the largest change is below 1e-10, with at most 2000 sweeps. The carry factor's top and bottom two are chosen by d_i with ties broken by the universe order. mu, Cov and the weights are all in foreign-currency terms; flip the sign only when mapping to USD_xxx pairs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-fundamentals-filippou-2026 --match yes` (or `--match no --note "..."`)
