# 10-Month Moving Average Long/Short Trend on G10 Currency Pairs (`ma10-long-short-g10-fx-zakamulin-2020`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Trend following with momentum versus moving averages: a tale of differences (Valeriy Zakamulin, Javier Giner, 2020). https://doi.org/10.1080/14697688.2020.1716057
- Found by: openalex (`doi:10.1080/14697688.2020.1716057#ma-trend-rule-on-g10-currency-pairs`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/14697688.2020.1716057?needAccess=true)
- One of several strategies in this paper: MA trend rule on G10 currency pairs: Long or short each of EUR_USD, GBP_USD, AUD_USD, USD_JPY, USD_CAD and USD_CHF depending on whether its month-end price is above or below its 10-month moving average, equally weighted, rebalanced monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's 10-month MA trend rule can be applied directly to six G10 currency pairs with daily ECB reference rates. This is a different asset class from the paper's main entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end price = last available daily price in each calendar month in the history window; 10 month-ends including the current one. About 700 sessions of history gives roughly 33 months, which is sufficient. Weights are signal/6 for each pair. Ignore the interest rate differential in the signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma10-long-short-g10-fx-zakamulin-2020 --match yes` (or `--match no --note "..."`)
