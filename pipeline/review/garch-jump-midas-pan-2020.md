# Volatility Timing with a GARCH-Jump-MIDAS Forecast (`garch-jump-midas-pan-2020`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Macroeconomic fundamentals, jump dynamics and expected volatility (Zhiyuan Pan, Ruijun Bu, Li Liu, Yudong Wang, 2020). https://doi.org/10.1080/14697688.2020.1736317
- Found by: openalex (`doi:10.1080/14697688.2020.1736317`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's use of the model is volatility timing on the S&P 500, which can be tested with SPY and a jump-augmented GARCH-MIDAS forecast built from daily prices. The macroeconomic inputs are proxied by the Treasury term spread from Yahoo yield indices, so this is a loose test based on the abstract only.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- The function must be deterministic. Parameters depend only on data up to the previous month-end, so they may be cached by that month.
- Evaluate the grid vectorised: loop once over days with a numpy vector of all parameter combinations.
- Break likelihood ties by the first combination in grid order (alpha, beta, lambda, kappa).
- Guard v_m and densities against log(0) with a tiny floor.
- The g recursion starts on the first day of the first month that has a long-run value. For days in the month of t, use tau from the 12 complete months before it, with the same coefficients and scaling constant. If t is the last session of its month, still treat the month of t as current.
- ^TNX and ^IRX have weight 0 always. Align them to SPY sessions and forward-fill.
- Yahoo quotes ^TNX and ^IRX in percent.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review garch-jump-midas-pan-2020 --match yes` (or `--match no --note "..."`)
