# Earnings Momentum on Seasonal Book Income Surprise Deciles (`book-income-surprise-thomas-2011`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Tax Expense Momentum (Jacob K. Kandathil Thomas, Frank Zhang, 2011). https://doi.org/10.1111/j.1475-679x.2011.00409.x
- Found by: openalex (`doi:10.1111/j.1475-679x.2011.00409.x#book-income-surprise-decile-spread`); text used: full text (https://repec.som.yale.edu/icfpub/publications/2531.pdf), read in memory, references and proofs removed (4,654 characters)
- One of several strategies in this paper: Book income surprise decile spread: Long the top and short the bottom decile of the year-over-year change in quarterly income before extraordinary items per share, scaled by assets per share four quarters earlier (Table 3, column 2). Same stock universe, monthly decisions, each stock held in the fourth to sixth months after its fiscal quarter ends.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms and reports a long-short decile portfolio on the book income surprise (Table 3, column 2), and it can be built from S&P 500 filed accounts. Its signal is earnings, not tax expense, although the paper shows the two are positively correlated.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Sample data, p. 9); our own choice: Restricting the universe to S&P 500 members and using SEC filings.
- Rule 2: found in the paper (Section 3, p. 10); our own choice: Share item fallbacks and the net income fallback.
- Rule 3: found in the paper (Section 3, p. 10); our own choice: The method of inferring splits from share counts, the 5% tolerance and the reporting-error bounds.
- Rule 4: found in the paper (Section 3, p. 9); our own choice: Treatment of period ends in the first 7 days of a month.
- Rule 5: found in the paper (Section 4.1, p. 18); our own choice: Point-in-time breakpoints, the 100-member minimum and the use of the previous quarter's breakpoints.
- Rule 6: found in the paper (Figure 1 caption); our own choice: Gross exposure of 100% on each side.
- Rule 7: found in the paper (Table 4 notes); our own choice: Pooling the monthly groups and resetting equal weights each month.

## Notes from extraction to coding
Find quarter q-4 as the filed quarter whose period end is 340 to 390 days before that of q; leave the stock out if there is none. The signal equals (IB_q * S_{q-4} * k / S_q - IB_{q-4}) / A_{q-4}, where k is the inferred split ratio (1 if none). The calendar quarter of a fiscal quarter is that of its end month after the 7-day adjustment. The ranking group includes every current member with a filed quarter ending in that calendar quarter, whether or not it is eligible this month. Compute percentiles with numpy's default linear interpolation. If the previous calendar quarter's group also has fewer than 100 members, skip those stocks. Return new weights at every month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review book-income-surprise-thomas-2011 --match yes` (or `--match no --note "..."`)
