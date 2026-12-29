# Middle-Ranked Country ETFs against the Equal-Weighted Basket (`country-etf-losers-veksler-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Avoid the Winners? Momentum and Reversal Among Single-Market Equity ETFs (Vitaly Veksler, Saiteja Puppala, Eugene Pinsky, 2026). https://doi.org/10.3390/ijfs14120345
- Found by: openalex (`doi:10.3390/ijfs14120345#middle-ranked-countries-against-the-basket`); text used: full text (https://www.mdpi.com/2227-7072/14/12/345/pdf), read in memory, references and proofs removed (20,850 characters), cut to the first 200,000 of 200,607 characters
- One of several strategies in this paper: Middle-ranked countries against the basket: At each half-year-end, rank the same 15 country ETFs on their past half-year return, go long those ranked 6 to 10 (1/5 each) and short all 15 in equal weights. Hold for six months.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines the Median portfolio (ranks 6 to 10 of 15 country ETFs, semiannual) in full and measures it against the equal-weighted portfolio of the same funds. It can be built exactly from daily ETF prices as a long-short spread.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, p. 12)
- Rule 2: found in the paper (Section 3.2, p. 14)
- Rule 3: found in the paper (Section 3.2, p. 14)
- Rule 4: found in the paper (Section 3.2, p. 14)
- Rule 5: found in the paper (Section 3.3, p. 15); our own choice: Taking the equal-weighted benchmark as a short position to form a long-short spread
- Rule 6: found in the paper (Section 3.2, p. 14)

## Notes from extraction to coding
Identify a formation date as a decision date whose month is June or December (with monthly rebalancing it is already the last session of the month). The previous formation price is the last close in the price window of the preceding December or June. On other month-ends return 'no change'. On the very first call, if no position is held and the date is not a June or December month-end, form the portfolio using the two most recent half-year-ends in the window, so the backtest is invested from the start. Break ties by ticker alphabetical order. Net the two legs into one weight per ticker (+2/15 or -1/15). If any ETF lacks a price at either formation date, rank only those with both prices, take ranks 6-10 and short the available ones in equal weights. This should not happen from 2018 on.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review country-etf-losers-veksler-2026 --match yes` (or `--match no --note "..."`)
