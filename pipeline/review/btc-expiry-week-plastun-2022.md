# Bitcoin Derivative Expiration Week (`btc-expiry-week-plastun-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Is There Any Witching in the Cryptocurrency Market? (Alex Plastun, L. Khomutenko, Serhii Bashlai, 2022). https://doi.org/10.3390/jrfm15020092
- Found by: openalex (`doi:10.3390/jrfm15020092`); text used: full text (https://www.mdpi.com/1911-8074/15/2/92/pdf?version=1645436682), read in memory, references and proofs removed (4,354 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define and simulate a calendar trade on Bitcoin (buy at the start of the derivative expiration week, sell at its end) that needs only daily BTC-USD prices and a date rule. The paper never states which date it treats as expiration day, so that part is our inference and the copy is graded low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.05, annual return: None, annual vol: None
- Where: Table 4 (p. 7), row w(0): long Bitcoin during the expiration week, 2018-2021, 48 trades, without transaction costs, risk-free rate 2%. The table's 133.67% profit is a sum over all trades, not an annual return.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and Methodology); our own choice: Investing 100% of NAV, with cash otherwise
- Rule 2: found in the paper (Section 1, Introduction); our own choice: The last Friday of the month as expiration day; the paper states no date
- Rule 3: found in the paper (Section 3, notation list); our own choice: Monday-to-Sunday week boundaries in UTC
- Rule 4: found in the paper (Section 4.2, Weekly Data)
- Rule 5: found in the paper (Section 4.2, Weekly Data); our own choice: Mapping the weekly open and close to Sunday closes under next-day execution

## Notes from extraction to coding
The signal uses only the calendar, not prices. For decision date t: d = t + 2 calendar days; friday = d + (4 - d.weekday()) days (Monday = 0, so Saturday and Sunday map back to the Friday just passed); d is in an expiration week if (friday + 7 days).month != friday.month. The target is 1.0 or 0.0 in BTC-USD. Return 'no change' when the target equals the current position, so trades happen only at entry and exit. Holiday shifts of the expiry to Thursday need no handling, because the day stays in the same week. Looking ahead on the calendar is not look-ahead bias, since expiry dates are known in advance.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-expiry-week-plastun-2022 --match yes` (or `--match no --note "..."`)
