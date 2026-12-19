# G10 Currency Pairs 200-Day Moving Average Long/Short (`fx-ma200-longshort-g10-marshall-2016`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: Time series momentum and moving average trading rules (Ben R. Marshall, Nhut H. Nguyen, Nuttawat Visaltanachoti, 2016). https://doi.org/10.1080/14697688.2016.1205209
- Found by: openalex (`doi:10.1080/14697688.2016.1205209#ma-rule-on-g10-currency-pairs`); text used: abstract only (no open full text)
- One of several strategies in this paper: MA rule on G10 currency pairs: Long or short each of the main G10 pairs (EUR_USD, GBP_USD, USD_JPY, AUD_USD, USD_CAD, USD_CHF, NZD_USD) by comparing the price with its 200-weekday moving average, equally weighted, rebalanced weekly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a price-versus-moving-average rule, which can be applied directly to G10 currency pairs using daily prices. This entry differs from the main entry because it trades currencies, not stocks or futures.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use weekdays as sessions; the 200-session window includes the decision date. Return 0 weight for any pair without 200 observations. Weekly rebalance on the last session of each week.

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
      `python -m pipeline review fx-ma200-longshort-g10-marshall-2016 --match yes` (or `--match no --note "..."`)
