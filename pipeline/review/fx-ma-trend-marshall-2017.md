# 200-Day Moving Average Trend Rule on G10 Currency Pairs (`fx-ma-trend-marshall-2017`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Time series momentum and moving average trading rules (Ben R. Marshall, Nhut H. Nguyen, Nuttawat Visaltanachoti, 2017). https://doi.org/10.1080/14697688.2016.1205209
- Found by: openalex (`doi:10.1080/14697688.2016.1205209#ma-rule-on-g10-currency-pairs`); text used: abstract only (no open full text)
- One of several strategies in this paper: MA rule on G10 currency pairs: Long or short each of the main G10 pairs (EUR_USD, GBP_USD, USD_JPY, AUD_USD, USD_CAD, USD_CHF, NZD_USD) by comparing the price with its 200-weekday moving average, equally weighted, rebalanced weekly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A price-versus-moving-average rule needs only daily currency prices, which the engine has for all seven G10 pairs. Applying it to currencies, long and short, is a distinct market test of the paper's rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute each pair's average on its own non-missing closes (drop NaNs, then take the last 200 values including the decision date). Return a weight for all seven pairs on every weekly decision, including the first. The warm-up history is long enough that all pairs should be active from the start of 2018.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-ma-trend-marshall-2017 --match yes` (or `--match no --note "..."`)
