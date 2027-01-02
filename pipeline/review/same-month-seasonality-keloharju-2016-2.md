# Same-Calendar-Month Stock Return Seasonality (Long-Short) (`same-month-seasonality-keloharju-2016-2`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Return Seasonalities (Matti Keloharju, Juhani T. Linnainmaa, Peter Mikael Nyberg, 2016). https://doi.org/10.1111/jofi.12398
- Found by: openalex (`doi:10.1111/jofi.12398`); text used: full text (https://www.nber.org/papers/w20815.pdf), read in memory, references and proofs removed (6,511 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms and tests a long-short decile portfolio of US stocks sorted on their average past return in the coming calendar month, which can be computed from daily prices on the S&P 500 members. It is graded low mainly because prices from 2016 allow only about 5 to 10 years of the authors' 20-year window.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.13, annual vol: 0.1664
- Where: Return: abstract, 13% a year for the individual-stock same-calendar-month strategy (Table 1, first row, gives 1.19% a month, t = 6.27). Volatility: Section 4.3, annualised volatility of the true seasonality strategy, 16.64%. Sample 1963-2011, all NYSE/Amex/Nasdaq stocks. No Sharpe ratio is reported for this strategy.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data); our own choice: S&P 500 members replace all listed stocks; month-end decision timing follows the monthly sort
- Rule 2: found in the paper (Section 4.2, description of Table 1); our own choice: Handling of missing month-end prices
- Rule 3: found in the paper (Section 4.1, p. 9-10); our own choice: Equal-weighted cross-sectional mean over current members
- Rule 4: found in the paper (Table 1 caption); our own choice: Using all available years when fewer than 20 exist
- Rule 5: found in the paper (Section 4.1, p. 9); our own choice: Five years read as 60 monthly returns; market value requirement; 100-stock minimum
- Rule 6: found in the paper (Table 1 caption); our own choice: Breakpoints over eligible members and rounding of the decile size
- Rule 7: found in the paper (Table 5 caption); our own choice: Market value taken on the decision date

## Notes from extraction to coding
Ask for the full available history (expanding window) and keep at most the 20 most recent observations of the target calendar month. The target month is the calendar month after the decision date's month (December decision -> January). The just-finished month counts towards the 60-return history and is demeaned like any other, but enters the signal only if it is the target calendar month, which it never is. Compute monthly returns without forward-filling missing prices. The demeaning average uses every current member with a return that month, whether or not it is eligible. Drop stocks with missing or non-positive market value before forming deciles. Break ties deterministically, for example by ticker. Before the first month with at least 100 eligible stocks (around the end of January 2021), return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review same-month-seasonality-keloharju-2016-2 --match yes` (or `--match no --note "..."`)
