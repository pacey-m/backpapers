# January Effect in G10 Currencies Against the Dollar (`january-effect-g10-usd-basket-kumar-2016`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: Do the calendar anomalies still exist? Evidence from Indian currency market (Satish Kumar, Rajesh Pathak, 2016). https://doi.org/10.1108/mf-05-2015-0146
- Found by: openalex (`doi:10.1108/mf-05-2015-0146#january-effect-in-g10-currencies`); text used: abstract only (no open full text)
- One of several strategies in this paper: January effect in G10 currencies: Long a basket of EUR, GBP and JPY against USD during January and flat otherwise, using EUR_USD, GBP_USD and USD_JPY with monthly rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The January effect can be tested with G10 currency pairs against the USD (EUR_USD, GBP_USD, USD_JPY) by holding the basket only in January, using the engine's forex calendar. It is a calendar rule, so it differs from the paper's day-of-week main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On each month-end decision date: if the month of the date is December, return +1/3, +1/3, -1/3 for EUR_USD, GBP_USD, USD_JPY. If the month is January, return all zeros (exit). Otherwise return zeros. The position therefore covers the January trading days via next-session execution. Weights must be zeros in all other months.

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
      `python -m pipeline review january-effect-g10-usd-basket-kumar-2016 --match yes` (or `--match no --note "..."`)
