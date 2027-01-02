# Currency Carry Terciles with Twelve-Month Holding (`fx-carry-12m-terciles-ibhawoh-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Countries Are Not Risk Factors: Frontier Valuation Without a Country Premium (Ejiye Jimeta (E.J.) Ibhawoh, 2026). https://doi.org/10.5281/zenodo.25814427
- Found by: openalex (`doi:10.5281/zenodo.25814427#currency-carry-sort`); text used: full text (https://zenodo.org/records/25814428/files/2026.12.30_Venoble_Countries-Are-Not-Risk-Factors_Final_v1.pdf), read in memory, references and proofs removed (12,374 characters)
- One of several strategies in this paper: Currency carry sort: The paper's carry benchmark: at each month-end, rank currencies by their twelve-month forward premium (the interest-rate difference in our data), buy the top third, sell the bottom third and hold each position for twelve months in overlapping monthly slices. The paper uses about 31 currencies including emerging and frontier ones, so our version would cover only the G10 part.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and reports a currency carry portfolio (terciles of the twelve-month forward premium, long top and short bottom), and the interest-rate difference in our daily FX data gives the same signal. Only the G10 part of the authors' universe can be traded.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.056, annual vol: None
- Where: Exhibit 11, row 'Official exit, pegs included', column 'Carry sort' (also Section 6.2): 5.60% per twelve months, t = 5.83, July 1998 to October 2025, about 31 currencies, overlapping monthly formation. No Sharpe ratio or volatility is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, Currencies); our own choice: Restricting the universe to the nine non-dollar G10 currencies, which the data force.
- Rule 2: found in the paper (Section 6.2); our own choice: Using the current interest-rate difference in place of the twelve-month forward premium.
- Rule 3: found in the paper (Exhibit 11, note); our own choice: Equal weights within each tercile and the tie-break order.
- Rule 4: found in the paper (Exhibit 12, note); our own choice: Implementing the overlapping returns as twelve equal monthly slices.
- Rule 5: found in the paper (Exhibit 11, note); our own choice: Monthly reset to netted target weights without rescaling.

## Notes from extraction to coding
Stateless construction: on each monthly decision date, take the last session of the current month and of each of the 11 previous calendar months from the history, and rank using the rate difference known on each of those days (last available value on or before that day). Average the 12 cohort weight vectors. Check the engine's sign convention for the pair rate difference; it should end up as foreign-currency rate minus USD rate for every currency. Convert currency weights to pair weights (EUR_USD, GBP_USD, AUD_USD, NZD_USD keep the sign; USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK flip it). If a currency has no rate on a formation date, leave it out of that cohort and use floor(n/3) names per side. Hold nothing until 12 month-end cohorts are available (data from 2015, so this is met before 2018). Do not renormalise the netted weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-carry-12m-terciles-ibhawoh-2026 --match yes` (or `--match no --note "..."`)
