# Half-Month Effect in the S&P 500 (Garg, Bodla and Chhabra) (`half-month-garg-2010`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Seasonal Anomalies in Stock Returns: A Study of Developed and Emerging Markets (Ashish Kumar Garg, Bhag Singh Bodla, Sangeeta Chhabra, 2010). https://doi.org/10.1177/ims.2010.1.2.165
- Found by: openalex (`doi:10.1177/ims.2010.1.2.165`); text used: full text (https://journal.iimshillong.ac.in/doi/pdf/10.5958/ims.2010.1.2.165.pdf), read in memory, references and proofs removed (6,301 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors suggest a half-month trade for both markets and show separate US figures for it, but report no returns for the trade, so it is built as a plain calendar rule on their finding. Only the US side (S&P 500) can be traded with our data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Data & Methodology, p. 167); our own choice: SPY as the instrument, the 100% long position and next-close execution
- Rule 2: found in the paper (Data & Methodology, p. 168)
- Rule 3: found in the paper (Conclusion and Policy Implications, p. 177); our own choice: The exact buy and sell closes and the decision dates needed for next-close execution
- Rule 4: found in the paper (Results, Semi-Monthly Effect, p. 171); our own choice: Holding cash, not a short position, in the second half

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry invents a turn-of-month trade, but the paper proposes its own half-month trade for both markets. Rule: hold SPY for returns of sessions dated 30th–31st of the prior month and 1st–14th, otherwise cash. Its US evidence (Table 3a) is also separate, whereas Table 4a merely repeats India's figures. (the paper: "buying stocks in the second half of the month and selling")

## Notes from extraction to coding
Let t be the decision date and d the second NYSE session strictly after t. Target 1.0 if d.day <= 14 or d.day >= 30, else 0.0. Return the target on every call. The weight decided on t earns the return of session t+2, so add no extra lag in the code.

Do not read future price rows to find d. Build the calendar deterministically as weekdays minus the NYSE holidays:
- New Year's Day: moved to Monday if it falls on Sunday; not observed on the preceding Friday if it falls on Saturday.
- Third Monday of January and third Monday of February.
- Good Friday (compute Easter).
- Last Monday of May.
- Juneteenth from 2022, Independence Day and Christmas: Saturday moves to Friday, Sunday moves to Monday.
- First Monday of September and fourth Thursday of November.
- One-off closures 2018-12-05 and 2025-01-09.

February has no 30th, so its following window starts on 1 March.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review half-month-garg-2010 --match yes` (or `--match no --note "..."`)
