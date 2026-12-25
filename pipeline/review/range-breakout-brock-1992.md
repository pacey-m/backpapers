# Dow 50-Day Trading Range Breakout with 10-Day Hold (`range-breakout-brock-1992`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Simple Technical Trading Rules and the Stochastic Properties of Stock Returns (William Brock, Josef Lakonishok, Blake D. LeBaron, 1992). https://doi.org/10.1111/j.1540-6261.1992.tb04681.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1992.tb04681.x#trading-range-breakout-on-the-dow`); text used: abstract only (no open full text)
- One of several strategies in this paper: Trading range breakout on the Dow: On DIA, daily: go long for 10 sessions when the close rises more than 1% above the highest close of the previous 50 sessions, and short for 10 sessions when it falls more than 1% below the lowest close of that window; otherwise stay in cash.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The trading range break-out rule needs only daily closes and can be run on DIA, a tradable Dow proxy. It is an event-driven rule with a fixed holding period, so it is distinct from a moving-average trend entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the range from the 50 closes before the current row (prices.iloc[-51:-1]); the comparisons are strict. Count k as the number of rows in the price history dated after the position's entry date (the execution date), so k = 0 on the entry day itself. Exit when k >= 9. While in a position with k < 9, return 'no change' so the position is not rebalanced daily. When flat with no signal, return zero weight or 'no change'. If an entry order is still pending, do not issue a conflicting one. With daily decisions and next-close execution it will have filled by the next call.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review range-breakout-brock-1992 --match yes` (or `--match no --note "..."`)
