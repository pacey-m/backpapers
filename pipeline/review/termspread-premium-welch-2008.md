# Equity Premium Timing with a Term-Spread Regression (`termspread-premium-welch-2008`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: A Comprehensive Look at The Empirical Performance of Equity Premium Prediction (Ivo Welch, Amit Goyal, 2008). https://doi.org/10.1093/rfs/hhm014
- Found by: openalex (`doi:10.1093/rfs/hhm014`); text used: open-access PDF (https://repec.som.yale.edu/icfpub/publications/2412.pdf), read in memory, references and proofs removed (8,195 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's test (a rolling regression forecast of the equity premium against the historical mean) can be traded with SPY and the Yahoo Treasury yield indices for predictors such as the term spread. The short history the engine allows and the long/short mapping make it a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
^TNX and ^IRX are yield levels in percent (for example 4.5 means 4.5%). ^IRX can be near zero or slightly negative (2015, 2020-2021); use the value as it is. Forward-fill a missing yield from the previous session before taking month-end values. Only the last row of each calendar month counts as a month-end. The oldest month in the history window may be partial, but its last session is still a valid month-end. Compute the slope with numpy and guard against zero variance in x. Because f minus the mean equals b*(x(t) - mean of the lagged x), treat differences below 1e-12 as equal. Never give the ^ tickers a non-zero weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review termspread-premium-welch-2008 --match yes` (or `--match no --note "..."`)
