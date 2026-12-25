# Value Among Momentum Losers (S&P 500 Long-Short) (`value-in-losers-asness-1997`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Interaction of Value and Momentum Strategies (Clifford S. Asness, 1997). https://doi.org/10.2469/faj.v53.n2.2069
- Found by: openalex (`doi:10.2469/faj.v53.n2.2069#value-among-momentum-losers`); text used: abstract only (no open full text)
- One of several strategies in this paper: Value among momentum losers: S&P 500 stocks in the bottom quintile of 12-month momentum (skipping the latest month): long the cheap ones and short the expensive ones, using the low versus high return from about two years to one year ago as the value proxy. Equal-weighted, monthly rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The conditional value spread among momentum losers can be tested on point-in-time S&P 500 members, using a past-return proxy for value because no accounting data are available. It is a long-short stock spread with its own signal, conditioned on low momentum.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end closes as the last available session of each calendar month in the history; the decision date is the month-end for t. You need 24 month-ends including t (P(t-23) through P(t)); if the history has fewer, return no positions. Do not forward-fill missing prices across month-ends. Restrict to the columns that are members on the decision date. Break ties in either sort by ticker in alphabetical order so results are deterministic. Make sure floating-point rounding does not push the sum of absolute weights above 2 (for example, scale by 0.999999).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review value-in-losers-asness-1997 --match yes` (or `--match no --note "..."`)
