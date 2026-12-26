# Business-Cycle Phase Timing Across Asset Classes (`business-cycle-timing-scherer-2020`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Practical Applications of Business Cycle–Related Timing of Alternative Risk Premia Strategies (Bernd Scherer, Matthias Apel, 2020). https://doi.org/10.3905/jai.22.s3.027
- Found by: openalex (`doi:10.3905/jai.22.s3.027`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The idea (rank strategies or assets by their past Sharpe ratio in the current business-cycle phase, then buy the best four and short the worst four) can be tested on a global asset-class ETF universe, with a market-price proxy for the economic indicators. Only the abstract is available, so this is a loose test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align all series on the NYSE sessions given and forward-fill gaps in the signal series (^TNX, ^IRX, ^VIX) before taking month-end values. The history window (about 700 sessions) may start mid-month. Treat that partial month's last close as a valid month-end value, since it is the true month-end. Recompute composites and phases from the window on each call. 'Month following s' means the daily returns dated after month-end s up to and including the next month-end. If an indicator's 12-value standard deviation is 0, set its z-score to 0. Break Sharpe ties by the order of the instrument list. Only rank assets that have complete returns over the selected months.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review business-cycle-timing-scherer-2020 --match yes` (or `--match no --note "..."`)
