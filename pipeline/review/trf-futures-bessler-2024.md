# Target-Factor Return Forecasts with Black-Litterman Weights across Futures (`trf-futures-bessler-2024`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Portfolio Optimization with Sector Return Prediction Models (Wolfgang Bessler, Dominik Wolff, 2024). https://doi.org/10.3390/jrfm17060254
- Found by: openalex (`doi:10.3390/jrfm17060254#target-factor-forecasts-across-futures-asset-classes`); text used: open-access PDF (https://www.mdpi.com/1911-8074/17/6/254/pdf?version=1718886577), read in memory, references and proofs removed (13,966 characters)
- One of several strategies in this paper: Target-factor forecasts across futures asset classes: The same monthly three-pass-filter forecast and Black-Litterman weighting, using price-based predictors, applied to a diverse futures set (ES=F, ZN=F, CL=F, GC=F, HG=F, ZC=F, ZS=F, 6E=F, 6J=F) to time and allocate across asset classes rather than US equity sectors.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's target-relevant-factor forecast with Black-Litterman weighting can be applied to futures using price-only predictors, which trades different asset classes from the US sector entry. The paper does not test this futures version, so it is a loose extension and no reported figure applies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Index sessions 0..T within the history window; T is the decision session. 'At least 252 earlier sessions' means s >= 252. Forward-fill isolated missing prices before computing returns. Precompute the predictor array (sessions x markets x 11) once per call and reuse it for all forecast-function calls. The standard deviation for standardising may use ddof=1. In pass 2, F = sum((phi - mean(phi)) * z) / sum((phi - mean(phi))^2) over the retained predictors; treat a denominator or F variance below 1e-12 as degenerate. The training grid is anchored at each e (e-21, e-26, ...). Use np.linalg.solve or pinv for numerical stability. If a market has too little data for its predictors, or its Omega is zero or not finite, return all-zero weights for that month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review trf-futures-bessler-2024 --match yes` (or `--match no --note "..."`)
