# G10 FX Monthly Trend (12-Month Sign Rule) (`g10-fx-monthly-trend-caporale-2019`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: Long memory and data frequency in financial markets (Guglielmo Maria Caporale, Luis A. Gil‐Alana, Alex Plastun, 2019). https://doi.org/10.1080/00949655.2019.1599377
- Found by: openalex (`doi:10.1080/00949655.2019.1599377#g10-fx-monthly-trend`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/00949655.2019.1599377?needAccess=true)
- One of several strategies in this paper: G10 FX monthly trend: At each month-end, go long a G10 currency pair (EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK) if its trailing 12-month return is positive and short if negative, equally weighted with gross exposure 1, rebalanced monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract implies trend-based profits at lower frequencies; the assigned variant, a 12-month time-series momentum rule on G10 currency pairs rebalanced monthly, is implementable with the engine's forex data.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the pair's own price (the base/quote rate); rollover is handled by the engine. Month-end 12 months earlier: use the price 12 month-ends back, or about 260 weekdays back. Weight is zero until 12 months of history are available.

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
      `python -m pipeline review g10-fx-monthly-trend-caporale-2019 --match yes` (or `--match no --note "..."`)
