# Long-Short 10-Month Moving Average on G10 Currency Pairs (`fx-sma10-afzal-2020`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Predicting Time-Lag Stock Return Using Tactical Asset Allocation Trading Strategies Across Global Stock Indices (Fahim Afzal, Pan Haiying, Farman Afzal, Faisal Ghafoor Bhatti, 2020). https://doi.org/10.5430/ijfr.v11n1p115
- Found by: openalex (`doi:10.5430/ijfr.v11n1p115#10-month-sma-timing-on-g10-currency-pairs`); text used: open-access PDF (http://www.sciedupress.com/journal/index.php/ijfr/article/download/16219/10253), read in memory, references and proofs removed (3,266 characters)
- One of several strategies in this paper: 10-month SMA timing on G10 currency pairs: Long a G10 pair (EUR_USD, GBP_USD, AUD_USD, USD_JPY, USD_CAD, USD_CHF, NZD_USD) when its month-end close is above its 10-month SMA, short when below, equal weights, monthly rebalance.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's moving-average timing rule needs only month-end prices, so it can be applied long-short to G10 currency pairs. Its returns come from a different asset class than the stock-index main entry, although the rule family is the same.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by grouping each pair's daily closes by calendar month and taking the last non-missing value. The decision date is the month's last session, so it is the latest month-end; use the last 10 such values. Weights are fixed at ±1/7 (divide by 7, not by the number of pairs with a signal). Do not add carry to the signal; the engine handles rollover on positions. The first decision needs no special handling, since currency history starts in 1999.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-sma10-afzal-2020 --match yes` (or `--match no --note "..."`)
