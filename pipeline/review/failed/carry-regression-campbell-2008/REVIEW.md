# Sign-Restricted Carry Regressions Across Futures (`carry-regression-campbell-2008`)

- Outcome: **failed** on 2026-12-26 (AI-generated, unverified)
- Paper: Predicting Excess Stock Returns Out of Sample: Can Anything Beat the Historical Average? (John Y. Campbell, Samuel Brodsky Thompson, 2008). https://doi.org/10.1093/rfs/hhm055
- Found by: openalex (`doi:10.1093/rfs/hhm055#restricted-carry-regressions-across-futures`); text used: open-access PDF (https://dash.harvard.edu/bitstreams/7312037c-4c39-6bd4-e053-0100007fdf3b/download), read in memory, references and proofs removed (6,850 characters)
- One of several strategies in this paper: Restricted carry regressions across futures: Monthly: for each of ES=F, ZN=F, ZB=F, CL=F, GC=F, HG=F, ZC=F, ZS=F, 6E=F, 6J=F and 6A=F, regress next-month returns on the market's own roll yield over the available window, set the slope to zero if it is negative, and go long or short according to the sign of the restricted forecast, scaled by inverse volatility. This applies the paper's theory-restricted forecasting to other asset classes.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The sign-restricted predictive regression can be run on each future's own roll yield using only futures prices and the engine's roll yields. It differs from a stock-market timing entry in both its predictor and its markets.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The regression needs roll yields at past month-ends. Use the engine's historical roll-yield series up to the decision date if the interface exposes it. If only the current value is readable, store it at each monthly call, keyed by date, and use the stored values, including any warm-up calls; markets stay flat until 24 pairs exist. Do not try to rebuild roll yields from back-adjusted price levels.

The current month-end has no next-month return, so it supplies only the x used for the forecast. No look-ahead: every r_t+1 must end on or before the decision date.

Compute daily returns on each market's own non-missing closes. A zero or missing volatility gives zero weight. Use a small tolerance when testing for zero variance in x. Apply the per-market cap before the gross-exposure scaling.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-regression-campbell-2008 --match yes` (or `--match no --note "..."`)
