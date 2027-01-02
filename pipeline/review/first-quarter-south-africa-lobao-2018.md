# First-Quarter Effect in South African Equities (`first-quarter-south-africa-lobao-2018`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Are African Stock Markets Inefficient? New Evidence on Seasonal Anomalies (Júlio Lob�ão, 2018). https://doi.org/10.2478/saeb-2018-0023
- Found by: openalex (`doi:10.2478/saeb-2018-0023#first-quarter-effect-in-south-african-equities`); text used: full text (https://saeb.feaa.uaic.ro/index.php/saeb/article/download/1095/126), read in memory, references and proofs removed (9,635 characters)
- One of several strategies in this paper: First-quarter effect in South African equities: Hold EZA from January through March, the quarter the paper finds strongest for South Africa, and stay in cash for the rest of the year. Positions change at month-ends.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors report a first-quarter effect for South Africa from a quarterly dummy regression but trade nothing, so it is built as a plain calendar trade with EZA. Its quarter-long holding period and signal differ from the pre-holiday and turn-of-the-month entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data); our own choice: EZA as the stand-in for the index.
- Rule 2: found in the paper (Section 4, discussion of Table 5); our own choice: Trading the finding as a long position, 100% weight and month-end execution.
- Rule 3: found in the paper (Section 5, Summary and Conclusion); our own choice: Holding cash, not a short position, outside the first quarter.

## Notes from extraction to coding
Rebalance M: on each decision date t (last session of the month), return EZA = 1.0 if t.month is in {12, 1, 2}, else 0.0. No price history is needed beyond the current date. The December 2017 month-end decision should give a long position for the first quarter of 2018. Return the explicit weight every month (1.0 again at the ends of January and February, which causes little or no trading).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review first-quarter-south-africa-lobao-2018 --match yes` (or `--match no --note "..."`)
