# Value and Momentum as a System (US stocks, 50/50 long-short) (`value-momentum-system-asness-2011`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Momentum in Japan: The Exception that Provesthe Rule (Clifford S. Asness, 2011). https://doi.org/10.3905/jpm.2011.37.4.067
- Found by: openalex (`doi:10.3905/jpm.2011.37.4.067`); text used: full text (https://www.aqr.com/-/media/AQR/Documents/Journal-Articles/JPM-Momentum-in-Japan---The-Exception-That-Proves-the-Rule.pdf), read in memory, references and proofs removed (3,236 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests a monthly 50/50 combination of long-short value (book-to-market) and momentum stock portfolios in four regions, including the US on its own. Both signals can be computed for S&P 500 members, while the UK, European and Japanese stock portfolios are out of reach.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.4, annual return: None, annual vol: None
- Where: Section 'Ex Post Optimal Portfolios', p. 71 (discussion of Exhibit 6): US 50/50 value/momentum long-short portfolio, July 1981 to December 2010, gross of trading costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Data Description, p. 68); our own choice: S&P 500 universe; excluding financials and REITs comes from the referenced paper and is not stated here
- Rule 2: found in the paper (Data Description, p. 68)
- Rule 3: found in the paper (Data Description, p. 68); our own choice: annual statements, book equity definition, exclusion of non-positive book and 18-month staleness limit
- Rule 4: found in the paper (Endnote 11, p. 74); our own choice: applying the requirement to both sorts, as the paper states it for the size factor
- Rule 5: found in the paper (Data Description, p. 68); our own choice: handling of the remainder when the number of stocks is not divisible by three
- Rule 6: found in the paper (Data Description, p. 68)
- Rule 7: found in the paper (Ex Post Optimal Portfolios, p. 71)
- Rule 8: found in the paper (Endnote 3); our own choice: trading at the next session's close

## Notes from extraction to coding
Use the last available close of each calendar month in the price window as the month-end price. With decision month t, momentum = P(end of t-1) / P(end of t-12) - 1. A stock missing either of those two prices, or with no price on the decision date, is not eligible.

For the 6-month lag, keep only fiscal years with period_end <= decision date minus 6 calendar months, take the latest of them, and reject it if period_end < decision date minus 18 months. Use the market value supplied on the decision date both for the book-to-market denominator and for value weighting within groups. A missing SIC code does not exclude a stock.

Sort deterministically, breaking ties by ticker. Compute each leg's weights so they sum to exactly 1, multiply by 0.5, and add across the two factors. Guard against floating-point gross exposure slightly above 2 (for example, scale down if the sum of absolute weights exceeds 2). If fewer than 30 stocks are eligible, return all-zero weights. The first decision only needs about 12 month-ends of prices, which are available from 2016.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review value-momentum-system-asness-2011 --match yes` (or `--match no --note "..."`)
