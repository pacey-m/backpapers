# Same-Half-Hour Continuation across Currency ETFs (`fx-halfhour-periodicity-murphy-2017`)

- Outcome: **failed** on 2026-12-27 (AI-generated, unverified)
- Paper: SHORT‐TERM RETURN PREDICTABILITY AND REPETITIVE INSTITUTIONAL NET ORDER ACTIVITY (Dermot Murphy, Ramabhadran S. Thirumalai, 2017). https://doi.org/10.1111/jfir.12131
- Found by: openalex (`doi:10.1111/jfir.12131#same-half-hour-continuation-in-g10-currencies`); text used: abstract only (no open full text)
- One of several strategies in this paper: Same-half-hour continuation in G10 currencies: Intraday cross-sectional rule on EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK: during one fixed active half hour (10:30-11:00 New York time), go long the pairs with the highest average return in that half hour over the past 20 sessions and short the lowest, then close the positions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The same-half-hour continuation rule can be tested intraday on US-listed currency ETFs, since currency pairs have no intraday prices in the engine. It applies the effect to a different asset class from the main entry, though it is only a loose proxy of the paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision times are "10:29" and "10:59". At 10:29 the current day's 10:30-11:00 bar does not exist yet, so use only the 20 prior NYSE sessions. Check whether bar timestamps mark the start or the end of the bar, so that the return used is exactly 10:30 to 11:00. The '20 sessions' are the last 20 sessions before today, whether or not each ETF has valid bars in them; do not reach further back to replace missing ones. Do not forward-fill missing bars. Take no position until 20 prior sessions exist. Early-close days are treated like any other day.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: FXA: no trades on 1 session(s), first 2024-06-26

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-halfhour-periodicity-murphy-2017 --match yes` (or `--match no --note "..."`)
