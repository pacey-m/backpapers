# Country ETF Same-Calendar-Month Seasonality (Long-Short) (`country-etf-same-month-seasonality-keloharju-2016`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Return Seasonalities (Matti Keloharju, Juhani T. Linnainmaa, Peter Mikael Nyberg, 2016). https://doi.org/10.1111/jofi.12398
- Found by: openalex (`doi:10.1111/jofi.12398#country-etf-same-month-seasonality`); text used: abstract only (no open full text)
- One of several strategies in this paper: Country ETF same-month seasonality: Each month, rank country equity ETFs (EWJ, EWG, EWU, EWQ, EWA, EWC, etc.) by average past same-calendar-month return, long top third and short bottom third, monthly rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Same-calendar-month seasonality can be computed from month-end closes of country ETFs. The long-short country sort is implementable, but with only 2 prior years of same-month returns because of the history limit.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end = last session of each calendar month. Use the closes at the last session of the month for P(k). Require at least 25 month-end observations; otherwise hold no position. Drop ETFs with NaN in any needed price.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review country-etf-same-month-seasonality-keloharju-2016 --match yes` (or `--match no --note "..."`)
