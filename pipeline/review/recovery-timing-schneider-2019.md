# Market Timing with Option-Recovered Sharpe Ratios (`recovery-timing-schneider-2019`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: (Almost) Model‐Free Recovery (Paul Georg Schneider, Fabio Trojani, 2019). https://doi.org/10.1111/jofi.12737
- Found by: openalex (`doi:10.1111/jofi.12737`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes conditional market-timing portfolios built from option-recovered moments of market returns. The VIX and SKEW indices give free daily proxies for the option-implied second and third moments, so a simplified version can be tested on SPY.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the daily SR series from the history window each time: align ^VIX and ^SKEW, forward-fill, then dropna. Take the last 504 values for the median. Set SPY to 0 if there are fewer than 252 values. The annualisation of v (divide by 12) is fixed and does not depend on the number of days in the month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review recovery-timing-schneider-2019 --match yes` (or `--match no --note "..."`)
