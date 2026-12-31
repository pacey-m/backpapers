# First-Quarter Effect in South African Equities (`tom-africa-eza-lobao-2018`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Are African Stock Markets Inefficient? New Evidence on Seasonal Anomalies (Júlio Lob�ão, 2018). https://doi.org/10.2478/saeb-2018-0023
- Found by: openalex (`doi:10.2478/saeb-2018-0023#first-quarter-effect-in-south-african-equities`); text used: full text (https://saeb.feaa.uaic.ro/index.php/saeb/article/download/1095/126), read in memory, references and proofs removed (9,635 characters)
- One of several strategies in this paper: First-quarter effect in South African equities: Hold EZA from January through March, the quarter the paper finds strongest for South Africa, and stay in cash for the rest of the year. Positions change at month-ends.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's quarter-of-the-year test reports the first quarter as the strong one, including for South Africa, and this calendar signal needs only daily prices. EZA is a close US-listed proxy for the FTSE/JSE All Share.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data); our own choice: EZA as the proxy and the 100% weight
- Rule 2: found in the paper (Section 4, discussion of Table 5)
- Rule 3: found in the paper (Section 3, Seasonality by months, quarters and semesters); our own choice: Holding cash in the second to fourth quarters
- Rule 4: our own choice: The whole rule: the daily decision, the two-session look-ahead on the NYSE calendar and the resulting fill timing

## Notes from extraction to coding
To find the two NYSE sessions after d without looking ahead, step forward over calendar days, skipping weekends and the holidays that matter near the two boundaries:
- Christmas: 25 December, observed on 24 December if it falls on a Saturday and on 26 December if it falls on a Sunday.
- New Year: 1 January, observed on 2 January if it falls on a Sunday. It is not observed on 31 December if it falls on a Saturday.
- Good Friday: Easter Sunday minus 2 days, computed with the standard Gregorian Easter algorithm. It can fall in late March or early April.

Other holidays do not affect the quarter boundaries, though skipping them does no harm. Take the month of the second session found. Return the target weight every day. The first decision needs no price history beyond the current date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tom-africa-eza-lobao-2018 --match yes` (or `--match no --note "..."`)
