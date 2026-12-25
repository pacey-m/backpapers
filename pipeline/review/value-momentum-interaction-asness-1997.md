# Momentum Among Expensive Stocks (Value-Momentum Interaction) (`value-momentum-interaction-asness-1997`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Interaction of Value and Momentum Strategies (Clifford S. Asness, 1997). https://doi.org/10.2469/faj.v53.n2.2069
- Found by: openalex (`doi:10.2469/faj.v53.n2.2069`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core idea, that momentum is strongest among expensive stocks, can be tested on point-in-time S&P 500 members if book-based value is replaced by a price-only long-term-return proxy. This is a loose test, because no accounting data is available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Offsets are in sessions (rows of the price frame): t is the last row, and t-21, t-252 and t-495 are iloc[-22], iloc[-253] and iloc[-496]. If fewer than 496 rows are available, return no positions. Drop any stock with NaN at any of the four points. Build quintiles from ranks over the eligible set, using rank(method='first') on columns sorted by ticker so ties are deterministic.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review value-momentum-interaction-asness-1997 --match yes` (or `--match no --note "..."`)
