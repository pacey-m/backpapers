# 10-Month SMA Long/Short Timing on G10 Currency Pairs (`sma10-g10-fx-long-short-afzal-2019`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: Predicting Time-Lag Stock Return Using Tactical Asset Allocation Trading Strategies Across Global Stock Indices (Fahim Afzal, Pan Haiying, Farman Afzal, Faisal Ghafoor Bhatti, 2019). https://doi.org/10.5430/ijfr.v11n1p115
- Found by: openalex (`doi:10.5430/ijfr.v11n1p115#10-month-sma-timing-on-g10-currency-pairs`); text used: open-access PDF (http://www.sciedupress.com/journal/index.php/ijfr/article/download/16219/10253), read in memory
- One of several strategies in this paper: 10-month SMA timing on G10 currency pairs: Long a G10 pair (EUR_USD, GBP_USD, AUD_USD, USD_JPY, USD_CAD, USD_CHF, NZD_USD) when its month-end close is above its 10-month SMA, short when below, equal weights, monthly rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's 10-month SMA timing rule can be applied to G10 currency pairs using month-end closes. This is a different asset class from the main equity-index entry, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Resample daily closes to month-end (last session of each calendar month) and use the last 10 month-end values including the current date. If fewer than 10 months of history are available, return no positions. Weights are signal/7 for each of the 7 pairs.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sma10-g10-fx-long-short-afzal-2019 --match yes` (or `--match no --note "..."`)
