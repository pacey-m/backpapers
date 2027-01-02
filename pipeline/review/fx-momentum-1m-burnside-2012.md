# One-Month Currency Momentum Against the Dollar (`fx-momentum-1m-burnside-2012`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Understanding the profitability of currency-trading strategies (Craig Burnside, Martin S. Eichenbaum, Sérgio Rebelo, 2012). http://hdl.handle.net/10419/103224
- Found by: openalex (`title:understanding the profitability of currency trading strategies#currency-momentum-one-month`); text used: full text (https://www.econstor.eu/bitstream/10419/103224/1/732714699.pdf), read in memory
- One of several strategies in this paper: Currency momentum (one month): Each month-end, go long each foreign currency against the US dollar if a long position in it (spot change plus interest difference) earned a positive return over the previous month, and short if it earned a negative one. Positions are equal-weighted across the same currencies and rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a monthly currency momentum portfolio, and its signal needs only spot rates and interest differences for currencies we have. It uses a different signal from the carry entry, and the paper finds the two payoffs roughly uncorrelated.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.6, annual return: 0.044, annual vol: 0.073
- Where: Text of 'Properties of Payoffs to Carry and Momentum', p. 10: equal-weighted monthly momentum portfolio of 20 currencies against the US dollar, March 1976 to January 2012.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Properties of Payoffs to Carry and Momentum, p. 10); our own choice: Restriction to the nine G10 currencies available in our data.
- Rule 2: found in the paper (Footnote 2, p. 13); our own choice: The exact return formula and taking the interest difference as of the previous month-end.
- Rule 3: found in the paper (Introduction, p. 10); our own choice: No position when the return is zero or missing.
- Rule 4: found in the paper (Properties of Payoffs to Carry and Momentum, p. 10); our own choice: Gross exposure of 1 (1/9 of NAV per currency).

## Notes from extraction to coding
Define S as dollars per unit of foreign currency: the pair price for EUR_USD, GBP_USD, AUD_USD and NZD_USD, and 1 / price for USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK. The interest difference must be foreign minus USD, so check the engine's sign convention and flip it for USD-base pairs if it is given as base minus quote. With s = sign of the one-month return, the pair weight is +s/9 for xxx_USD pairs and -s/9 for USD_xxx pairs. 'Previous month-end' is the last available session of the prior calendar month. The first decision needs one earlier month-end. Do not redistribute the weight of a flat or missing currency to the others.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-momentum-1m-burnside-2012 --match yes` (or `--match no --note "..."`)
