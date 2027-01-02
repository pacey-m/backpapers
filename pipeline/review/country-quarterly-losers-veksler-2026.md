# Quarterly Country-ETF Losers Against the Basket (`country-quarterly-losers-veksler-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Avoid the Winners? Momentum and Reversal Among Single-Market Equity ETFs (Vitaly Veksler, Saiteja Puppala, Eugene Pinsky, 2026). https://doi.org/10.3390/ijfs14120345
- Found by: openalex (`doi:10.3390/ijfs14120345#quarterly-country-losers-against-the-basket`); text used: full text (https://www.mdpi.com/2227-7072/14/12/345/pdf), read in memory, references and proofs removed (20,850 characters)
- One of several strategies in this paper: Quarterly country losers against the basket: At each quarter-end, go long the five of the same 15 country ETFs with the lowest past-quarter return (1/5 each) and short all 15 in equal weights (1/15 each). Hold for one quarter.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests the quarterly Loser portfolio of country ETFs and measures it against the equal-weighted basket of the same funds, and daily adjusted prices are all it needs. It differs from the library's annual anti-winner entries in side (buys losers) and horizon (one quarter), so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, Introduction, p. 2)
- Rule 2: found in the paper (Section 3.2, Portfolio Construction, p. 14)
- Rule 3: found in the paper (Section 3.2, p. 14)
- Rule 4: found in the paper (Section 3.2, p. 14); our own choice: Tie-breaking by ticker in alphabetical order
- Rule 5: found in the paper (Section 3.2, p. 14)
- Rule 6: found in the paper (Table 28 note, Section 5.8, p. 38); our own choice: Holding the difference as one netted long-short position
- Rule 7: found in the paper (Section 3.2, p. 14); our own choice: The position taken at the start of the backtest

## Notes from extraction to coding
The function is called at every month-end. Return target weights only when the decision date's month is 3, 6, 9 or 12; otherwise return 'no change'. The exception is the first call with no open position: compute the ranking from the last two completed quarter-ends in the price history (for example, September and December closes) and return those weights. A quarter-end close is the last available close in that calendar quarter. Sort by (return, ticker) ascending and take the first five. Weights are +2/15 for the five Losers and -1/15 for the other ten. If any ETF lacks a price at either quarter-end (not expected after 2012), exclude it from the ranking and spread the short leg equally over the ETFs that have both prices.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review country-quarterly-losers-veksler-2026 --match yes` (or `--match no --note "..."`)
