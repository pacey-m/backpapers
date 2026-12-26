# G10 Currency Trend from Long-Memory Persistence (12-Month) (`fx-trend-g10-caporale-2019`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Long memory and data frequency in financial markets (Guglielmo Maria Caporale, Luis A. Gil‐Alana, Alex Plastun, 2019). https://doi.org/10.1080/00949655.2019.1599377
- Found by: openalex (`doi:10.1080/00949655.2019.1599377#g10-fx-monthly-trend`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/00949655.2019.1599377?needAccess=true)
- One of several strategies in this paper: G10 FX monthly trend: At each month-end, go long a G10 currency pair (EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK) if its trailing 12-month return is positive and short if negative, equally weighted with gross exposure 1, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract says persistence makes trend-based trading potentially profitable and covers FOREX, and a monthly trend rule on G10 pairs can be tested directly with daily currency prices. It uses different instruments from a stock-market trend rule, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes from the history passed in by taking the last non-missing close per calendar month; the decision date is the current month's end. Compare month-end [-1] with month-end [-13]. Compute each pair independently; weights are fixed at 1/9 in size regardless of how many pairs have data. The signal ignores interest-rate differentials, although the engine still applies rollover to the positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-trend-g10-caporale-2019 --match yes` (or `--match no --note "..."`)
