# G10 Currency Carry: High minus Low Forward Discount (`fx-carry-high-minus-low-krecetovs-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Essays on empirical asset pricing (Aleksejs Krecetovs, 2016). https://doi.org/10.25560/44527
- Found by: openalex (`doi:10.25560/44527#currency-carry-high-minus-low-forward-discount`); text used: full text (https://spiral.imperial.ac.uk/server/api/core/bitstreams/a47b10f6-80c1-4b33-b35c-8eb2fea9a9d3/content), read in memory, references and proofs removed (31,809 characters)
- One of several strategies in this paper: Currency carry: high minus low forward discount: Chapter 3 (Table 3.C.8): each month, sort currencies on their forward discount, or interest-rate difference against the US dollar, into six equal-weighted portfolios. Go long the highest-yielding portfolio and short the lowest-yielding one.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Chapter 3 states a monthly high-minus-low currency carry portfolio and reports its returns. Forward-discount sorting can be reproduced on G10 currency pairs with interest-rate differences, and it is unrelated to the equity reversal and acceleration entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.03, annual return: 0.0826, annual vol: 0.0801
- Where: Table 3.C.8 (summary statistics: carry trade portfolios), CAR column (P6 minus P1), Blue Chip Economic Indicators panel with month-end formation, July 1993 to July 2013, 48 currencies, net of bid-ask spreads. The Consensus Forecasts panel gives Sharpe 0.92, mean 7.76% and volatility 8.43%.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.3, Exchange rates and excess returns); our own choice: Restricting to the nine non-dollar G10 currencies.
- Rule 2: found in the paper (Section 3.6, Portfolio-level excess returns); our own choice: Using central-bank and money-market rate differences in place of forward quotes, measured at month-end.
- Rule 3: found in the paper (Section 3.6, Portfolio-level excess returns); our own choice: Two currencies in each extreme portfolio, since nine currencies do not split evenly into six.
- Rule 4: found in the paper (Table 3.C.8 caption); our own choice: Scaling each leg to 100% of NAV.
- Rule 5: found in the paper (Table 3.C.8 caption)

## Notes from extraction to coding
Use the engine's interest-rate difference for each pair and convert it to 'foreign minus USD'. If the engine reports base minus quote, keep the sign for EUR_USD, GBP_USD, AUD_USD and NZD_USD and flip it for USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK. Flip the weight sign for the USD_XXX pairs in the same way. Break ties deterministically, for example by the order of the instruments list with a stable sort. If a currency has no rate or price on a decision date, rank only the available ones and still take two per leg; with fewer than four available, hold nothing. The first decision is the first month-end with data, and no warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-carry-high-minus-low-krecetovs-2016 --match yes` (or `--match no --note "..."`)
