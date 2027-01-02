# Bitcoin Expiration-Day Short (`btc-expiry-day-short-plastun-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Is There Any Witching in the Cryptocurrency Market? (Alex Plastun, L. Khomutenko, Serhii Bashlai, 2022). https://doi.org/10.3390/jrfm15020092
- Found by: openalex (`doi:10.3390/jrfm15020092#expiration-day-short`); text used: full text (https://www.mdpi.com/1911-8074/15/2/92/pdf?version=1645436682), read in memory, references and proofs removed (4,354 characters)
- One of several strategies in this paper: Expiration-day short: Sell Bitcoin (BTC-USD) short at the start of the monthly derivative expiration day and close the position at the end of that day (daily data, Table 2, row d(0)).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state and test this trade themselves: sell Bitcoin at the start of the expiration day and close at its end. It differs from the expiration-week entry in direction and horizon, but the paper never defines the expiration date, so that part is our choice.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.4, annual return: None, annual vol: None
- Where: Table 2, row d(0), p. 6: short on the expiration day, daily data 2018-2021, 48 trades, before costs. The Sharpe ratio follows the paper's own formula (equation 7, 2% risk-free rate). The 38.25% profit in the same row is a sum over all trades, not an annual return.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and Methodology)
- Rule 2: found in the paper (Section 1, Introduction); our own choice: The last Friday of the month as the expiration day, and no holiday adjustment
- Rule 3: found in the paper (Section 4.1, Daily Data); our own choice: Position size of 100% of NAV; entry at the previous day's close
- Rule 4: found in the paper (Section 4.1, Daily Data)

## Notes from extraction to coding
The signal depends only on the calendar. For a decision date t, let x = t + 2 calendar days. x is an expiration day if x.weekday() == 4 and (x + 7 days).month != x.month. If so, return weight -1.0 for BTC-USD, otherwise 0.0. Because trades fill at the next session's close, the short is then held from Thursday's close to Friday's close only. No price history or warm-up is needed, and computing the calendar date ahead of time is not look-ahead. The paper defines returns as open/close - 1, so its positive figures for d(0) mean the price fell; the trade it states for d(0) is a sale.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-expiry-day-short-plastun-2022 --match yes` (or `--match no --note "..."`)
