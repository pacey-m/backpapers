# Dollar Carry on Sterling, Euro and Canadian Dollar (`fx-carry-pattern-bauer-2012`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: An International Dynamic Term Structure Model with Economic Restrictions and Unspanned Risks (Gregory H. Bauer, Antonio Diez de los Ríos, 2012). https://doi.org/10.34989/swp-2012-5
- Found by: openalex (`doi:10.34989/swp-2012-5`); text used: full text (https://www.econstor.eu/bitstream/10419/80799/1/686653319.pdf), read in memory, references and proofs removed (18,343 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states no trading strategy, but it tests on returns and reports that sterling, euro (mark) and Canadian dollar excess returns are higher when their interest rate exceeds the US rate. The engine can trade that finding with currency pairs and rate differentials; the rule itself is ours.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.2, Data and summary statistics); our own choice: Equal one-third slices per currency.
- Rule 2: found in the paper (Section 5.2, Prices of risk (Table 6, Panel B)); our own choice: Trading only the sign of the rate gap, long or short.
- Rule 3: found in the paper (Section 2.1, Notation, equation (3)); our own choice: Twelve overlapping monthly slices to hold for one year.
- Rule 4: found in the paper (Section 2.1, Notation); our own choice: Monthly rebalancing with no filters, stops or scaling.

## Notes from extraction to coding
Use the engine's per-pair annual interest-rate difference, and check its sign convention. If it is base minus quote, the pair weight is simply (1/3) times the average over 12 month-ends of sign(difference) for all three pairs, including USD_CAD (a positive USD-minus-CAD gap means long USD_CAD). Take month-end values as the difference on the last session of each month, read from the history available on the decision date. Make no position until 12 month-end observations exist (the history from 1999 covers this before 2018). A missing difference at a month-end uses the latest earlier value. Gross exposure never exceeds 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-carry-pattern-bauer-2012 --match yes` (or `--match no --note "..."`)
