# Dow Fair Value from the Frequency of Negative Overreactions (`dow-overreaction-contrarian-caporale-2019`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: On stock price overreactions: frequency, seasonality and information content (Guglielmo Maria Caporale, Alex Plastun, 2019). https://doi.org/10.2139/ssrn.3198485
- Found by: openalex (`doi:10.2139/ssrn.3198485`); text used: full text (https://www.econstor.eu/bitstream/10419/314075/1/1689564903.pdf), read in memory, references and proofs removed (4,576 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's only trading idea for its main market is a monthly fair-value rule for the Dow, built from the count of large down days, and it needs only daily index prices. The earlier entry (fade one-day moves and hold two sessions) is not in this paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3 Methodology); our own choice: Trading through DIA.
- Rule 2: found in the paper (Section 3, equation (1))
- Rule 3: found in the paper (Appendix A, Table A2 (static approach, monthly counts)); our own choice: The -0.01 value is inferred from the counts and the return histogram (Table 1); the text of Section 4 states -0.005.
- Rule 4: found in the paper (Section 3, after equation (4))
- Rule 5: found in the paper (Section 4, equation (8) and closing summary); our own choice: Turning the model return into a price level from the previous month-end close.
- Rule 6: found in the paper (Section 4, last paragraph); our own choice: Monthly evaluation, one-month holding period, cash otherwise, and the estimate of time out of the market.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules count days at or below -0.005, as the text says, but the paper's static counts behind the 0.011 - 0.002N equation (2.45 monthly; 4 in 2017) fit roughly -0.01. Its histogram puts about 1,790 days below -0.005, versus 822 counted. Use -0.01 so N matches the coefficients. (the paper: "Mean 5.038690 2.446429 2.592262 19.39634")

## Notes from extraction to coding
Universe is DIA and ^DJI; the ^DJI weight is always 0. Compute daily log returns on the full ^DJI series before filtering to the decision month, so the first day of the month uses the prior month's last close. The decision date is the last session of the month. The previous month-end close is the last ^DJI close before the decision month. If it is missing, or ^DJI data is missing for the month, return zero weight. Count days with log return <= -0.01. Use the condition r_month < 0.011 - 0.002*N, with strict inequality.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dow-overreaction-contrarian-caporale-2019 --match yes` (or `--match no --note "..."`)
