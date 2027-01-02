# Industry Same-Calendar-Month Seasonality (Long-Short) (`industry-seasonality-keloharju-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Return Seasonalities (Matti Keloharju, Juhani T. Linnainmaa, Peter Mikael Nyberg, 2016). https://doi.org/10.1111/jofi.12398
- Found by: openalex (`doi:10.1111/jofi.12398#industry-same-calendar-month-seasonality`); text used: full text (https://www.nber.org/papers/w20815.pdf), read in memory, references and proofs removed (6,511 characters)
- One of several strategies in this paper: Industry Same-Calendar-Month Seasonality: Each month, rank the 17 Fama-French value-weighted industries on their average same-calendar-month return over the prior 20 years; long the top two and short the bottom two.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms a same-calendar-month long-short on 17 Fama-French industry portfolios, which can be approximated from S&P 500 members. The paper does form these industries each June, and the rules now follow that schedule, but past index membership and past market values are not available to the code, so this remains a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 1 caption); our own choice: Restricting the stocks to S&P 500 members with a SIC code and market value.
- Rule 2: found in the paper (Table 5 caption); our own choice: The SIC ranges are not in the paper; they are transcribed from Fama-French's 17-industry definitions.
- Rule 3: found in the paper (Section 4.2, discussion of Table 1); our own choice: Estimating June market values from decision-date values and price changes, and the fallback to the first month-end in the data.
- Rule 4: found in the paper (Section 4.2, discussion of Table 1); our own choice: Using the members of the decision date for past returns.
- Rule 5: found in the paper (Section 4.1)
- Rule 6: found in the paper (Table 1 caption); our own choice: The 5-year minimum is the paper's sample rule from Section 4.1, applied here to industry histories.
- Rule 7: found in the paper (Table 1 caption); our own choice: The minimum of 10 ranked industries.
- Rule 8: found in the paper (Table 5 caption); our own choice: Equal split between the two industries on each side, and the estimate of June market values.
- Rule 9: found in the paper (Table 8 caption)

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules rebuild past industry returns from decision-date members, weighted by back-scaled current market values. The paper's industries are formed each June and value-weighted until next June. Use point-in-time data: each past month's return from the members and market values of that time, grouped at the preceding June; trade June-formed industries too. (the paper: "We construct all portfolios except momentum in June of year")

## Notes from extraction to coding
The target month is the calendar month after the decision date. Its same-month observations are the returns of that month in earlier years only.

The formation month-end for month m is the last session of the latest June that ends before month m begins. For the traded July portfolio, decided at the end of June, that is the decision date itself. A past June uses the June before it.

The weight of a stock in past month m reduces to (market value on the decision date) * close(previous month-end) / close(decision date). The June formation matters through which stocks are included: a stock without a price at the formation month-end is left out until the next formation.

A monthly return needs the closes of both the previous and the current month-end. Do not forward-fill across gaps. The current month of the decision date is complete on the decision date.

Skip stocks with a missing SIC code, or a missing or non-positive market value. A stock with no price at a past month-end drops out of that month only. An industry with no usable stock in a month has no return that month and is left out of that month's cross-sectional mean.

Compare SIC codes as integers (for example, agriculture code 0100 is 100). Apply the listed ranges inclusively and send unmatched codes to Other.

Break score ties by the order in which the industries are listed in the rules. An industry with fewer than 5 same-month observations is not ranked.

With prices from early 2016, expect no positions until about early 2021. January may need one more year than other months because its 2016 return has no prior month-end. Return all zero weights whenever fewer than 10 industries qualify.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review industry-seasonality-keloharju-2016 --match yes` (or `--match no --note "..."`)
