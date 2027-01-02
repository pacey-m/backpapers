# High-Minus-Low Currency Carry Trade (`fx-carry-falconio-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Carry Trades and Monetary Conditions (Andrea Falconio, 2016). https://doi.org/10.2139/ssrn.2854134
- Found by: openalex (`doi:10.2139/ssrn.2854134`); text used: full text (https://www.ecb.europa.eu//pub/pdf/scpwps/ecbwp1968.pdf), read in memory, references and proofs removed (2,912 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's headline version times the carry trade on changes in the federal funds rate, which a currency-pair universe cannot read. The paper also forms and reports the unconditional high-minus-low carry portfolio, net of costs, and that can be copied on the G10 currencies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.63, annual return: 0.0562, annual vol: 0.0895
- Where: Table 1, Panel B (net of transaction costs), H/L column: unconditional carry portfolio, 37-currency data set, November 1983 to December 2007. For January 2008 to June 2015, Table 2, Panel B gives a Sharpe ratio of -0.13.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1 Data); our own choice: Restriction to the nine G10 currencies, forced by the data
- Rule 2: found in the paper (Section 3 Empirical framework)
- Rule 3: found in the paper (Section 3 Empirical framework); our own choice: Two currencies in each extreme portfolio
- Rule 4: found in the paper (Section 3 Empirical framework)
- Rule 5: found in the paper (Section 4.1 Currency portfolio returns)

## Notes from extraction to coding
Check the engine's sign convention for the pair's interest-rate difference. What must be ranked is the foreign currency rate minus the USD rate: for XXX_USD pairs that is base minus quote, and for USD_XXX pairs it is the negative of base minus quote. Break ties deterministically by currency code in alphabetical order (our choice). If a currency has no price or rate on the decision date, leave it out of the ranking and keep two per side, provided at least four currencies are available; otherwise hold nothing. Gross exposure is exactly 2.0, so make sure rounding does not push it above the limit. Reset the weights to +/-50% at every month-end, even if the membership has not changed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-carry-falconio-2016 --match yes` (or `--match no --note "..."`)
