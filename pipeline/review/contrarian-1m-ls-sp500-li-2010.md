# Same-Calendar-Month Seasonality (Annual-Lag Winners minus Losers) (`contrarian-1m-ls-sp500-li-2010`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Momentum and seasonality in Chinese stock markets (Bin Li, Judy Qiu, Yanhui Wu, 2010). https://research-repository.uwa.edu.au/en/publications/3a26e17a-6bbf-4b9d-a99a-02a6ed228a5c
- Found by: openalex (`title:momentum and seasonality in chinese stock markets#same-calendar-month-stock-seasonality`); text used: full text (https://research-repository.griffith.edu.au/server/api/core/bitstreams/7117cc47-2bf6-41e6-bf50-f42b67fb4097/content), read in memory, references and proofs removed (2,980 characters)
- One of several strategies in this paper: Same-calendar-month stock seasonality: At each month-end, rank S&P 500 members by their return in the single month 12 months before the coming month (the annual lag, Table 4 'Year 1 ANN'), buy the top decile, short the bottom decile, equal-weighted, and hold one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines the annual-lag (same-calendar-month) decile strategy in Table 4 (Year 1, ANN), and it needs only monthly prices. We apply it unchanged to point-in-time S&P 500 members instead of Chinese A-shares.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data, p. 26); our own choice: S&P 500 members instead of Chinese A-shares; eligibility requires the two signal prices and a current price
- Rule 2: found in the paper (Section 3.2.1, p. 27)
- Rule 3: found in the paper (Table 4 notes, p. 34); our own choice: group size rounded down
- Rule 4: found in the paper (Table 4 notes, p. 34)
- Rule 5: found in the paper (Section 4.3, p. 35)

## Notes from extraction to coding
Take month-end closes as the last available session of each calendar month in the history window. With the decision on the last session of month m, the signal month is m-11 (close at end of m-11 over close at end of m-12), so at least 13 month-end observations are needed. Return no positions until enough history exists. Do not forward-fill missing month-end prices across months; drop stocks missing either price or the current price. Break ties deterministically, for example by ticker. With n eligible stocks and k = n // 10, go long the k highest at +1/k each and short the k lowest at -1/k each.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review contrarian-1m-ls-sp500-li-2010 --match yes` (or `--match no --note "..."`)
