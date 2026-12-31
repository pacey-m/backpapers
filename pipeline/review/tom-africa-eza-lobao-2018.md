# Turn-of-the-Month Effect in South African Equities (`tom-africa-eza-lobao-2018`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Are African Stock Markets Inefficient? New Evidence on Seasonal Anomalies (Júlio Lob�ão, 2018). https://doi.org/10.2478/saeb-2018-0023
- Found by: openalex (`doi:10.2478/saeb-2018-0023`); text used: full text (https://saeb.feaa.uaic.ro/index.php/saeb/article/download/1095/126), read in memory, references and proofs removed (9,635 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The turn-of-the-month rule needs only daily closes and a trading calendar, and South Africa, one of the markets where the paper finds it significant, can be traded through the EZA ETF.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data); our own choice: EZA as the proxy for the index
- Rule 2: found in the paper (Section 3, Turn-of-the-month effect); our own choice: NYSE sessions instead of Johannesburg sessions
- Rule 3: found in the paper (Section 4, discussion after Table 10); our own choice: 100% long position and the order timing needed to earn the window's returns
- Rule 4: found in the paper (Section 4, text before Table 10); our own choice: Holding cash outside the window

## Notes from extraction to coding
On decision date t, let d be the second NYSE session after t. Return EZA = 1.0 if d is the last session of its month or one of the first three sessions of its month, else 0.0. This gives 1.0 on four consecutive decision dates, from the third-to-last session of a month through the second session of the next, so the entry fills at the close of the second-to-last session and the exit fills at the close of the third session. Do not look up future sessions in the price data. Build the NYSE calendar deterministically from the holiday rules using pandas: New Year's Day (Sunday moves to Monday; a Saturday holiday is not observed on the Friday), MLK Day, Presidents Day, Good Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas. For Independence Day, Juneteenth and Christmas, Saturday moves to Friday and Sunday to Monday. The one-off closures 2018-12-05 and 2025-01-09 were announced in advance and may be listed as non-sessions. Always return an explicit weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tom-africa-eza-lobao-2018 --match yes` (or `--match no --note "..."`)
