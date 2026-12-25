# Equity Style Rotation on Variance Risk Premium and Risk Regime (`vrp-regime-factor-rotation-luo-2013`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Dynamic allocation: extremes, tail dependence, and regime Shifts (Luo, Yin, Sheng Wang, Javed Jussa, 2025). https://doi.org/10.48550/arxiv.2506.12587
- Found by: openalex (`arxiv:2506.12587#vrp-and-regime-equity-factor-rotation`); text used: arXiv PDF (https://arxiv.org/pdf/2506.12587), read in memory, references and proofs removed (4,465 characters)
- One of several strategies in this paper: VRP and regime equity factor rotation: Monthly, forecast the returns of equity style spreads (value, momentum, quality, size and low-volatility ETFs, each against a broad market ETF) from the lagged variance risk premium and the risk-regime dummy. Go long the spreads with the highest forecasts and short those with the lowest.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The factor-rotation rule can be tested with long-lived US style ETFs, the VIX and daily prices, with a simplified risk-regime flag. It is a market-neutral rotation between equity styles, so it differs from an asset-allocation main entry in both signal use and instruments.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.91, annual return: 0.053, annual vol: 0.059
- Where: Figure 106 (p. 65), 'MaxMeanCVaR, style rotation': the factor rotation model using VRP and the risk-regime dummy, with a GARCH-DCC-Copula risk model and maximum mean-CVaR optimisation, monthly from November 2004 to 2013.

## Notes from extraction to coding
Forward-fill ^VIX onto the ETF sessions if a value is missing. The current decision date is the latest month-end. Count a month-end as usable only if x is defined there (after the 60-return burn-in) and 21 SPY returns precede it. A pair needs consecutive month-ends. Use numpy.linalg.lstsq. If a 2-means cluster becomes empty, keep its previous centre. Return explicit zero weights for the signal-only tickers. If any of the five ETFs lacks data for a month, leave that month out for all spreads.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 756 needs 2 more sessions before 2015-01-02; reduce lookback or move config.DATA_START earlier

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vrp-regime-factor-rotation-luo-2013 --match yes` (or `--match no --note "..."`)
