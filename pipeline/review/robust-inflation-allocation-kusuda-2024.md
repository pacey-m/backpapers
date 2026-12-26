# Robust Stock, Treasury and TIPS Timing on Rate and Inflation States (`robust-inflation-allocation-kusuda-2024`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: A Linear Approximate Robust Strategic Asset Allocation with Inflation-Deflation Hedging Demand (Koji Kusuda, Kentaro Kikuchi, 2024). https://doi.org/10.21203/rs.3.rs-3012011/v2
- Found by: openalex (`doi:10.21203/rs.3.rs-3012011/v2`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper derives an optimal allocation whose weights move with two market state variables, and that timing idea can be loosely tested with stock, Treasury and TIPS ETFs plus Yahoo yield indices. Only the abstract is available, so the model is replaced by a simple price-based approximation.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Both ^TNX and ^IRX are quoted in percent; use ^TNX as is in the regression and divide ^IRX by 100 for the cash return. They are signal-only, so their weight is always 0. Restrict the data to dates where SPY, IEF and TIP all have prices. The 126-session mean needs a full window. A regression observation is complete only if both state variables, the forward return and ^IRX are all present. Take the most recent 504 complete observations (at least 252). Solve with np.linalg.lstsq for the regressions and np.linalg.solve (or pinv if singular) for Sigma. If any state variable is missing on the decision date, hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review robust-inflation-allocation-kusuda-2024 --match yes` (or `--match no --note "..."`)
