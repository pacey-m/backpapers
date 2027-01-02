# Carry Trade with a Dollar-Pegged Currency (Saudi Riyal, via USD) (`pegged-riyal-carry-alali-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Profitability of Using Pegged Currencies in Carry Trade: A Case of Saudi Riyal (Musaed Sulaiman AlAli, Lamyaa S. AlAli, Fatema K. AlKhalifa, 2016). https://doi.org/10.11114/aef.v3i1.1306
- Found by: openalex (`doi:10.11114/aef.v3i1.1306`); text used: full text (https://redfame.com/journal/index.php/aef/article/download/1306/1326), read in memory, references and proofs removed (6,028 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a plain monthly carry rule that needs only interest-rate differences. The riyal is pegged to the US dollar, so the dollar can stand in for it, and four of the six counter-currencies are available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 2 (p. 106), column CT, gives a Sharpe ratio of 0.043 and a mean return of 1.065 (percent) as averages over six pairs, not for a combined portfolio. It is not entered here because the paper does not say the ratio is annualised, and the size of the tabulated standard deviations suggests that it is not on a standard annual basis.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and Empirical Results, p. 104); our own choice: US dollar in place of the pegged riyal; Korean won and Singapore dollar pairs omitted
- Rule 2: found in the paper (Section 3, p. 104); our own choice: decision on the last session of the month
- Rule 3: found in the paper (Abstract, p. 102); our own choice: no position when the difference is zero or unavailable
- Rule 4: found in the paper (Section 3, p. 105); our own choice: combining the pairs into one equal-weighted portfolio with 25% per pair

## Notes from extraction to coding
Use the engine's annual interest-rate difference for each pair, taken as base minus quote: USD minus JPY for USD_JPY, GBP minus USD for GBP_USD, USD minus CAD for USD_CAD, USD minus CHF for USD_CHF. The weight is 0.25 times the sign of that difference, so no further flipping by pair convention is needed. Set all four weights at every month-end, including the first one available. No price history or warm-up is required.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review pegged-riyal-carry-alali-2016 --match yes` (or `--match no --note "..."`)
