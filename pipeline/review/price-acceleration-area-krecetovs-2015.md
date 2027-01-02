# Price Acceleration Long-Short (Area Under the Month's Price Path) (`price-acceleration-area-krecetovs-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Essays on empirical asset pricing (Aleksejs Krecetovs, 2015). https://doi.org/10.25560/44527
- Found by: openalex (`doi:10.25560/44527#price-acceleration-area-measure-aca-long-short`); text used: full text (https://spiral.imperial.ac.uk/server/api/core/bitstreams/a47b10f6-80c1-4b33-b35c-8eb2fea9a9d3/content), read in memory, references and proofs removed (31,809 characters)
- One of several strategies in this paper: Price acceleration (area measure, acA) long-short: Chapter 4: each month-end, for individual US stocks, sum over the month's days the gap between the straight line joining the start and end prices and the actual price (acA), industry-adjusted. Go long the lowest value-weighted decile and short the highest, holding one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Chapter 4 defines the area-based acceleration signal and tests a value-weighted decile long-short on US stocks, which daily prices, S&P 500 members and SIC codes can reproduce. It is a different signal from the library's last-five-days reversal, since it uses the shape of the whole month's price path, although the two are correlated.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.86, annual return: 0.144, annual vol: None
- Where: Chapter 4, Section 4.4 text with Table 4.2: acA low-minus-high, value-weighted deciles, all filtered CRSP stocks, 1993-2014, gross of costs. The Sharpe ratio is the annualised figure in the text; the 14.4% is the text's annualised value of the roughly 1.2% monthly mean.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.4, Portfolio sorts and LMH strategies; Section 4.3, Signals); our own choice: Using S&P 500 members instead of all CRSP common stocks, not applying the price and size filters, and requiring a market value.
- Rule 2: found in the paper (Section 4.3, Signals, below Equation 4.1); our own choice: Rebasing the price path to 1 at the previous month-end close.
- Rule 3: found in the paper (Section 4.3, Signals, Equation 4.1); our own choice: Including the starting price in the interpolated line, which the printed formula omits.
- Rule 4: found in the paper (Section 4.3, Signals); our own choice: Equal-weighted industry mean over eligible members, and assigning unmatched SIC codes to 'Other'.
- Rule 5: found in the paper (Section 4.4, Portfolio sorts and LMH strategies); our own choice: Decile breakpoints computed from all eligible members.
- Rule 6: found in the paper (Section 4.4, Portfolio sorts and LMH strategies)
- Rule 7: found in the paper (Section 4.4, Portfolio sorts and LMH strategies)

## Notes from extraction to coding
The formation month is the calendar month of the decision date. Its sessions are all price rows in that month. P0 is the last row of the previous month. Drop any stock with a NaN close among these N+1 rows. The t = N term is zero, so summing to N-1 or N gives the same value.

The sign matters: line minus actual. High adjusted acA is shorted and low adjusted acA is bought.

Encode the Fama-French 49 SIC ranges (Kenneth French's Siccodes49 definition) as a lookup in the code. Any code not covered goes to industry 49 (Other). A stock alone in its industry gets an adjusted value of 0.

Decile size is floor(count / 10). Break ties deterministically (sort by value, then ticker). If fewer than 100 stocks are eligible, hold nothing. Normalise value weights within each side over the selected names, so the long side sums to +1 and the short side to -1 (gross exposure exactly 2; guard against floating-point excess).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review price-acceleration-area-krecetovs-2015 --match yes` (or `--match no --note "..."`)
