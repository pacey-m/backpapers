# Middle-Ranked Country ETFs Against the Basket (Semiannual) (`midrank-country-etfs-veksler-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Avoid the Winners? Momentum and Reversal Among Single-Market Equity ETFs (Vitaly Veksler, Saiteja Puppala, Eugene Pinsky, 2026). https://doi.org/10.3390/ijfs14120345
- Found by: openalex (`doi:10.3390/ijfs14120345#middle-ranked-countries-against-the-basket`); text used: full text (https://www.mdpi.com/2227-7072/14/12/345/pdf), read in memory, references and proofs removed (20,850 characters)
- One of several strategies in this paper: Middle-ranked countries against the basket: At each half-year-end, rank the same 15 country ETFs on their past half-year return, go long those ranked 6 to 10 (1/5 each) and short all 15 in equal weights. Hold for six months.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines the semiannual Median portfolio and the semiannual equal-weighted basket of the same 15 ETFs, and measures the return of one minus the other, all from daily ETF prices we have. It differs from the library's entries by holding the middle of the ranking on a six-month horizon.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, Data)
- Rule 2: found in the paper (Section 3.2, Portfolio Construction)
- Rule 3: found in the paper (Section 3.2, Portfolio Construction, after Equation (1))
- Rule 4: found in the paper (Section 3.2, Portfolio Construction); our own choice: Alphabetical tie-break.
- Rule 5: found in the paper (Section 3.2, Portfolio Construction)
- Rule 6: found in the paper (Section 3.3, Benchmarks, item 1); our own choice: Holding the equal-weighted benchmark as a short position.
- Rule 7: found in the paper (Table 28 note); our own choice: Netting the two legs into a single traded long-short position.
- Rule 8: found in the paper (Section 3.2, Portfolio Construction)

## Notes from extraction to coding
The function is called at each month-end. Return 'no change' unless the month is June or December. If no position is held yet (the first call of the backtest is not a June or December month-end), form the portfolio from the ranking at the most recent June or December month-end, using only data up to that date, so the backtest does not sit in cash for months. The formation start price is the last available adjusted close in December (for a June ranking) or June (for a December ranking). The first possible ranking with data from 2015 is December 2015. If any ETF lacks either price, make no change. Build the weights as long leg plus short leg so that they sum to zero.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review midrank-country-etfs-veksler-2026 --match yes` (or `--match no --note "..."`)
