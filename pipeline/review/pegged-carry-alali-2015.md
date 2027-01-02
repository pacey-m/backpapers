# Carry Trade with a Dollar-Pegged Currency (Qatari Riyal) (`pegged-carry-alali-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Carry Trade Profitability Using Pegged Currency: A Case of the Qatari Riyal (Musaed Sulaiman AlAli, Yaser A. AlKulaib, 2015). https://doi.org/10.5539/ijef.v7n10p215
- Found by: openalex (`doi:10.5539/ijef.v7n10p215`); text used: full text (https://www.ccsenet.org/journal/index.php/ijef/article/download/51749/28559), read in memory, references and proofs removed (5,528 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a plain monthly carry trade on riyal pairs, which can be copied on four of its six pairs with the US dollar standing in for the pegged riyal. Its forecast-based version needs money supply and industrial production data that the engine does not have.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.35, annual return: 0.0051, annual vol: None
- Where: Table 2 (Cumulative results), CT column: averages over all six riyal pairs, 2001-2011, including SGD and KRW. The Sharpe ratio appears to be annualised mean return divided by monthly standard deviation, so it is probably overstated as an annual Sharpe ratio; check before publishing. The 2.60 standard deviation appears to be monthly and is not entered as annual volatility.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and Empirical Results); our own choice: US dollar used in place of the pegged riyal; only the four G10 pairs are kept
- Rule 2: found in the paper (Section 3, Data and Empirical Results)
- Rule 3: found in the paper (Section 2, Method, before equation (3)); our own choice: No position when the rates are equal or missing
- Rule 4: found in the paper (Section 3, discussion of mean returns); our own choice: Equal weights of 25% per pair in one combined portfolio

## Notes from extraction to coding
No lookback is needed, so the first decision is the first month-end available in the backtest. Confirm that the engine's rate difference for a pair is base minus quote, so that a long position in the pair earns positive carry when the value is positive; for USD_JPY, USD_CHF and USD_CAD a positive value means long USD. Treat NaN as weight 0 for that pair and keep the other weights at 25% (do not redistribute). Reset all weights to +/-25% at each month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review pegged-carry-alali-2015 --match yes` (or `--match no --note "..."`)
