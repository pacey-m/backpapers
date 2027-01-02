# Bitcoin Day-After-Expiration Long (`btc-post-expiry-long-plastun-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Is There Any Witching in the Cryptocurrency Market? (Alex Plastun, L. Khomutenko, Serhii Bashlai, 2022). https://doi.org/10.3390/jrfm15020092
- Found by: openalex (`doi:10.3390/jrfm15020092#day-after-expiration-long`); text used: full text (https://www.mdpi.com/1911-8074/15/2/92/pdf?version=1645436682), read in memory, references and proofs removed (4,354 characters)
- One of several strategies in this paper: Day-after-expiration long: Buy Bitcoin (BTC-USD) at the start of the day following the monthly derivative expiration day and sell at the end of that day (daily data, Table 2, row d(+1)).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state and test a separate one-day trade that buys Bitcoin on the day after expiration, and it needs only daily BTC-USD prices. It holds a different day, and the opposite side, from the expiration-day short, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.25, annual return: None, annual vol: None
- Where: Table 2, row d(+1), daily data 2018-2021: long on the day after expiry, 48 trades, 54% successful, total profit 26.41% (0.55% per trade), Sharpe ratio 0.25, before transaction costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and Methodology)
- Rule 2: found in the paper (Section 1, Introduction); our own choice: Dating expiry as the last Friday of each month, with no holiday adjustment; the paper does not state the date.
- Rule 3: found in the paper (Section 4.1, Daily Data); our own choice: Position size of 100% of NAV; entry at the previous daily close as the stand-in for the day's open.
- Rule 4: found in the paper (Section 4.1, Daily Data)

## Notes from extraction to coding
On decision date t, let n = t + 1 calendar day. The target is BTC-USD = 1.0 if n is a Friday (weekday 4) and n + 7 days falls in a different month; otherwise 0.0. Work this out from the calendar date alone, not from the price index, since n is after t. Return an explicit target every day, so that the position bought at the close of E is sold at the close of E+1. This also handles month and year boundaries: if E is the last day of a month, the held day is the 1st of the next month. No price history or warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-post-expiry-long-plastun-2022 --match yes` (or `--match no --note "..."`)
