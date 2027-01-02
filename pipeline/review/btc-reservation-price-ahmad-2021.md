# Bitcoin Reservation-Price Buy-Low Sell-High in 15-Day Periods (`btc-reservation-price-ahmad-2021`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Using algorithmic trading to analyze short term profitability of Bitcoin (Iftikhar Ahmad, Muhammad Ovais Ahmad, Mohammed A. Alqarni, Abdulwahab Ali Almazroi, Muhammad Imran Khan Khalil, 2021). https://doi.org/10.7717/peerj-cs.337
- Found by: openalex (`doi:10.7717/peerj-cs.337#reservation-price-buy-low-sell-high-on-bitcoin`); text used: full text (https://pmc.ncbi.nlm.nih.gov/articles/PMC7959592/), read in memory, references and proofs removed (7,116 characters)
- One of several strategies in this paper: Reservation price buy-low, sell-high on Bitcoin: The El-Yaniv reservation-price rule on daily BTC-USD over 15-day trading periods: buy when the price is at or below a threshold derived from lower and upper price bounds, and sell when it is at or above it. The paper does not say how the bounds are estimated.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests the El-Yaniv reservation-price rule on daily Bitcoin prices, and its buy-low, sell-high signal differs from the moving-average crossover already in the library. It does not say how the price bounds are estimated, so we take them from the previous period and grade the copy low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Research Questions and Data Set, Data); our own choice: Full-NAV long or cash sizing, and the expected share of time in cash.
- Rule 2: found in the paper (Experimental Setup, Buy and hold strategy (parameter paragraph)); our own choice: Non-overlapping periods anchored at 2011-01-01.
- Rule 3: found in the paper (Reservation price algorithms); our own choice: Estimating m and M as the low and high close of the preceding 15-day period.
- Rule 4: found in the paper (Reservation price algorithms); our own choice: The formula sqrt(m*M) is not printed in the text; it is El-Yaniv's.
- Rule 5: found in the paper (Reservation price algorithms); our own choice: One purchase per period, applied to the dollar price of Bitcoin.
- Rule 6: found in the paper (Reservation price algorithms); our own choice: One round trip per period.
- Rule 7: our own choice: Forced sale of any open position at the end of each period.

## Notes from extraction to coding
Compute the position statelessly on every call from the close history. Find the current period from (date - 2011-01-01).days // 15. Take m and M from the rows whose dates fall in period k-1. If fewer than 10 closes are available there (our choice, for data gaps or the start of history), stay in cash. Then walk through the current period's closes up to and including the decision date with three states: waiting, long, done. From waiting, go to long if day <= 13 and close <= T. From long, go to done on a later day if close >= T. A buy and a sell never happen on the same day. Return weight 1.0 if the state is long and the current day is <= 13, otherwise 0.0. Use the calendar day number from the date, not the row count, so a missing row does not shift the periods.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-reservation-price-ahmad-2021 --match yes` (or `--match no --note "..."`)
