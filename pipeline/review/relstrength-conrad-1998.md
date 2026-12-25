# Return-Weighted Relative Strength (6-Month Momentum) in Stocks (`relstrength-conrad-1998`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: An Anatomy of Trading Strategies (Jennifer S. Conrad, Gautam Kaul, 1998). https://doi.org/10.1093/rfs/11.3.489
- Found by: openalex (`doi:10.1093/rfs/11.3.489`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's return-based strategies need only past prices, so the medium-horizon momentum version it finds usually profitable can be tested on point-in-time S&P 500 stocks. Only the abstract is available, so the construction details are documented assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Twelve month-ends of history are needed for all six cohorts (month-end 0 back to month-end 11), about 260 sessions; request a window of at least that. If a cohort's earlier month-end is not available or it has fewer than 100 eligible stocks, leave it out and average over the remaining cohorts. If no cohort is valid, hold nothing. Do not forward-fill a price across a missing month-end. Use the current partial month's decision date as month-end 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review relstrength-conrad-1998 --match yes` (or `--match no --note "..."`)
