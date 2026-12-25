# Dividend-Price Ratio Timing of the Equity Premium (`dp-premium-timing-welch-2008`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: A Comprehensive Look at The Empirical Performance of Equity Premium Prediction (Ivo Welch, Amit Goyal, 2008). https://doi.org/10.1093/rfs/hhm014
- Found by: openalex (`doi:10.1093/rfs/hhm014#dividend-price-ratio-premium-timing`); text used: open-access PDF (https://repec.som.yale.edu/icfpub/publications/2412.pdf), read in memory, references and proofs removed (8,195 characters)
- One of several strategies in this paper: Dividend-price ratio premium timing: Monthly rolling regression of the S&P 500 excess return on the lagged log dividend-price ratio, with trailing 12-month dividends inferred from ^SP500TR versus ^GSPC. Long SPY if the forecast is above the historical mean, short if below.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The dividend-price ratio forecast can be rebuilt from free daily index data, with dividends inferred from the gap between the S&P 500 total-return and price indices. The short history the engine supplies makes it a loose test of the paper's long-sample regression.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-ends are the last available session of each calendar month in the history. The first month in the window may be partial; its last session is still a valid month-end. 'Month-end 12 months earlier' means 12 positions back in the consecutive month-end series, and its own div_s is excluded from the sum. The first session in the window has no div_s, which never enters a 12-month sum under this definition. Drop any pair with a NaN in x or y (for example a missing ^IRX at the start). Use closed-form OLS or numpy.linalg.lstsq; if the variance of x is zero, hold cash. Return weights for SPY only (others 0). The decision is recomputed from scratch each month with no state.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dp-premium-timing-welch-2008 --match yes` (or `--match no --note "..."`)
