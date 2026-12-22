# 10-Month Moving-Average Trend Filter on G10 Currency Pairs (`fx-trend-10m-sma-g10-clare-2017`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Reducing Sequence Risk Using Trend Following and the CAPE Ratio (Andrew Clare, James Seaton, Peter N. Smith, Stephen Thomas, 2017). https://doi.org/10.2469/faj.v73.n4.5
- Found by: openalex (`doi:10.2469/faj.v73.n4.5#10-month-trend-filter-on-g10-currency-pairs`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/17447/1/Reducing%20sequence%20risk%20-%20FINAL.pdf), read in memory
- One of several strategies in this paper: 10-month trend filter on G10 currency pairs: For EUR_USD, GBP_USD, AUD_USD, USD_JPY and USD_CHF, go long when the month-end rate is above its 10-month average and short when below, equal weights, rebalanced monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's 10-month moving-average trend filter is simple to compute from daily prices. The requested variant applies it long/short to five G10 currency pairs, which is distinct from the S&P 500 and futures entries already in the library.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end samples: use the last available session of each calendar month in the history window (about 700 weekdays holds well over 10 months). The 10-point average includes the current month-end. Weights are +/-0.2 each, with no hold-flat state. Carry/rollover is handled by the engine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fx-trend-10m-sma-g10-clare-2017 --match yes` (or `--match no --note "..."`)
