# Cointegration Pairs Trading on Large Crypto Coins (`crypto-coint-pairs-zscore-fang-2022`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Cryptocurrency trading: a comprehensive survey (Fan Fang, Carmine Ventre, Michail Basios, Leslie Kanthan, David Martínez‐Rego, Fan Wu, Lingbo Li, 2022). https://doi.org/10.1186/s40854-021-00321-6
- Found by: openalex (`doi:10.1186/s40854-021-00321-6#crypto-cointegration-pairs-trading`); text used: open-access PDF (https://jfin-swufe.springeropen.com/counter/pdf/10.1186/s40854-021-00321-6), read in memory, cut to the first 200,000 of 210,913 characters
- One of several strategies in this paper: Crypto cointegration pairs trading: Select cointegrated pairs among large crypto coins on a trailing window, trade the z-score of the spread (enter at ±2, exit near 0), long one coin and short the other, rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The survey describes cointegration-based pairs trading on crypto (van den Broek and Sharif; Fil), which can be tested with daily crypto closes. Details are not given, so standard Gatev/Engle-Granger style choices are filled in and documented.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Crypto calendar is 365 days. Lookback is 250 days, so coins need ~250 days before 2018-01-01; coins listed 2017-11 will delay the start slightly, so drop pairs with insufficient history rather than failing. Track entry dates for the 30-day time stop. Compute the ADF t-stat by simple OLS: dS_t = a + g*S_{t-1} + e, t = g/se(g).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crypto-coint-pairs-zscore-fang-2022 --match yes` (or `--match no --note "..."`)
