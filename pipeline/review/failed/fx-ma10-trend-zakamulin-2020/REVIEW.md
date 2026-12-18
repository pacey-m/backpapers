# 10-Month Moving Average Trend Rule on G10 Currency Pairs (`fx-ma10-trend-zakamulin-2020`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: Trend following with momentum versus moving averages: a tale of differences (Valeriy Zakamulin, Javier Giner, 2020). https://doi.org/10.1080/14697688.2020.1716057
- Found by: openalex (`doi:10.1080/14697688.2020.1716057#ma-trend-rule-on-g10-currency-pairs`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/14697688.2020.1716057?needAccess=true)
- One of several strategies in this paper: MA trend rule on G10 currency pairs: Long or short each of EUR_USD, GBP_USD, AUD_USD, USD_JPY, USD_CAD and USD_CHF depending on whether its month-end price is above or below its 10-month moving average, equally weighted, rebalanced monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The 10-month moving-average trend rule applies directly to daily G10 currency pairs using the engine's forex data. It is a distinct asset class from the paper's main entry, and long and short positions make it a real trend rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last available daily price of each calendar month as the month-end price. Skip decisions until 10 month-end prices exist. A tie counts as short.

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
      `python -m pipeline review fx-ma10-trend-zakamulin-2020 --match yes` (or `--match no --note "..."`)
