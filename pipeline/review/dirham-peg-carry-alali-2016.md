# Dollar-Peg (UAE Dirham) Monthly Carry Trade (`dirham-peg-carry-alali-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Use of Gulf Cooperation Council Currencies in Carry Trade: A Case Study of United Arab Emirates Dirham (Musaed Sulaiman AlAli, 2016). https://doi.org/10.5430/ijfr.v7n4p117
- Found by: openalex (`doi:10.5430/ijfr.v7n4p117`); text used: full text (https://www.sciedu.ca/journal/index.php/ijfr/article/download/9852/5980), read in memory, references and proofs removed (9,574 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a monthly carry trade whose signal, the sign of the interest rate differential, can be computed from our currency data, with the US dollar standing in for the dollar-pegged dirham. Its forecast-enhanced version needs money supply and industrial production data, so the conventional carry trade is described.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.028, annual return: None, annual vol: None
- Where: Table 4, p. 124, column CT (conventional carry trade, average of all six AED pairs including KRW and SGD, 2001-2011). The paper does not say whether this mean-over-standard-deviation ratio is annualised.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and Empirical Results, p. 120); our own choice: US dollar in place of the dirham; won and Singapore dollar pairs dropped
- Rule 2: found in the paper (Section 2, Methodology, p. 119); our own choice: no position when the difference is zero or missing
- Rule 3: found in the paper (Section 3, p. 120); our own choice: equal-weighted combined portfolio with 100% gross exposure
- Rule 4: found in the paper (Section 2, Methodology, p. 119); our own choice: month-end decision day

## Notes from extraction to coding
Monthly rebalance. For each pair take the interest rate difference on the decision date (confirm the engine's sign convention is base minus quote; long the pair must mean long the higher-rate currency). Weight = 0.25 * sign(difference), with 0 for a zero or NaN value. Do not redistribute the weight of a skipped pair to the others. No lookback is needed, so the first decision can be the first month-end available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dirham-peg-carry-alali-2016 --match yes` (or `--match no --note "..."`)
