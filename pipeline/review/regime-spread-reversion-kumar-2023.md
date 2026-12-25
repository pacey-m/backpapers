# Regime-Switching Reversion in Commodity Futures Pairs (`regime-spread-reversion-kumar-2023`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Modeling Credit Spreads through Regime Switching with Gradual Transition (Pravesh Kumar, Rahul Sathyajit, Alexander Rudin, 2023). https://doi.org/10.3905/jfi.2023.1.164
- Found by: openalex (`doi:10.3905/jfi.2023.1.164#regime-switching-reversion-on-commodity-futures-spreads`); text used: abstract only (no open full text)
- One of several strategies in this paper: Regime-switching reversion on commodity futures spreads: Apply the same two-state gradual-transition model weekly to detrended cumulative relative returns of related futures pairs (CL=F/BZ=F, ZC=F/ZW=F, GC=F/SI=F). Go long or short each pair according to the model's forecast next-week spread change.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The two-state switching model with gradual transition can be estimated from past weekly prices alone and applied to three related commodity futures pairs. It is a market-neutral reversion signal on different instruments from the paper's high-yield credit application, so it is not a near-copy of the main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly series: group the daily closes by week (e.g. resample 'W-FRI', last), drop empty weeks, and drop rows where either leg of the pair is missing. A week cut off by the decision date is the current week. If a price is zero or negative, treat that weekly return as 0.

The regression uses t = 2..N of y, conditioning on y(1). EM initialisation: fit a single-regime OLS AR(1) giving c, phi and residual std s. Set c(1) = c - s, c(2) = c + s, sigma(1) = sigma(2) = s, both stay probabilities 0.95, and initial state probabilities 0.5/0.5. To break symmetry in volatility as well, sigma(1) = 0.7s and sigma(2) = 1.3s is acceptable; use exactly these values for determinism.

M-step: solve jointly for [c1, c2, phi] by weighted least squares on the stacked data for both states, with weights gamma_j(t) / sigma_j^2 using the previous sigmas. If phi falls outside [0, 0.99], clip it and recompute each c(j) as the gamma-weighted mean of y(t) - phi*y(t-1). Then update the variances with the floor, and the transition matrix from the smoothed joint probabilities. Set the initial state probabilities to the smoothed probabilities of the first observation.

Scale each filter step to avoid underflow (normalise the probabilities and accumulate the log of the normaliser). If s is essentially zero or any value is non-finite, set the pair flat. The strategy returns a full weight set every week.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review regime-spread-reversion-kumar-2023 --match yes` (or `--match no --note "..."`)
