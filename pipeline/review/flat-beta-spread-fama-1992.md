# Flat Beta-Return Line: Beta-Neutral Low-Minus-High Beta Stocks (`flat-beta-spread-fama-1992`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Cross-Section of Expected Stock Returns (Eugene F. Fama, Kenneth R. French, 1992). https://doi.org/10.1111/j.1540-6261.1992.tb04398.x
- Found by: openalex (`doi:10.2307/2329112#flat-beta-return-relation-beta-neutral-low-minus-high-beta`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/j.1540-6261.1992.tb04398.x)
- One of several strategies in this paper: Flat beta-return relation: beta-neutral low-minus-high beta: Each month, rank S&P 500 members (point-in-time) by market beta against SPY estimated from about 500 sessions of daily returns, buy the lowest-beta group and short the highest-beta group, scaling each leg by its beta so the net beta is near zero. This trades the paper's finding that higher beta earns no higher average return.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's finding that higher market beta earns no higher average return can be tested with daily prices of point-in-time S&P 500 members and SPY, as a beta-neutral long low-beta, short high-beta spread.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns with no forward fill (e.g. pct_change(fill_method=None)). The SPY lagged return is SPY's return shifted by one session. Regress per stock on its own valid rows (np.linalg.lstsq with a constant, the current and the lagged SPY return). Exclude SPY from the ranked columns. Break beta ties by ticker name so the result is deterministic. The universe changes over time, so work from the columns given on each date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review flat-beta-spread-fama-1992 --match yes` (or `--match no --note "..."`)
