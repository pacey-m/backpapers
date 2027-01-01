# Weekly Contrarian Stock Reversal (`weekly-reversal-lehmann-1990`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Fads, Martingales, and Market Efficiency (Bruce N. Lehmann, 1990). https://doi.org/10.2307/2937816
- Found by: openalex (`doi:10.2307/2937816`); text used: full text (https://doi.org/10.3386/w2533), read in memory, references and proofs removed (3,188 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a zero-investment weekly reversal portfolio on individual US stocks that needs only prices. Its four-day-signal version can be executed exactly on daily closes, on S&P 500 members instead of all NYSE and AMEX stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.6281, annual vol: 0.1699
- Where: Table 1, Panel B (weights from the first four days of the previous week), 52-week horizon, p. 26: mean and standard deviation of summed weekly profits per $1 long and $1 short, 1962-1986, before transaction costs, NYSE and AMEX stocks. No Sharpe ratio is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, p. 12); our own choice: S&P 500 members replace NYSE and AMEX stocks, and eligibility is judged at the decision date.
- Rule 2: found in the paper (Section 3, p. 12); our own choice: Deciding on the last session before Tuesday, including the holiday handling.
- Rule 3: found in the paper (Section 3, p. 14)
- Rule 4: found in the paper (Section 3, p. 13, equation 18)
- Rule 5: found in the paper (Section 4, p. 17)

## Notes from extraction to coding
The function is called daily (D). It must detect the decision day without looking ahead: date t is a decision day if the next NYSE session after t is on or after the coming Tuesday, and t is before that Tuesday.

In practice t is a Monday, or a Friday when the following Monday is an NYSE holiday. Compute Monday holidays from calendar rules (pandas date arithmetic): third Monday of January, third Monday of February, last Monday of May, first Monday of September, and 1 January, 19 June (from 2022), 4 July or 25 December when it falls on a Monday or is observed on a Monday (it fell on Sunday).

The start of the signal window is the last session in the price index dated on or before the Tuesday preceding the decision date (6 days before a Monday; 3 days before a Friday that precedes a holiday Monday).

Exclude stocks with NaN at either end and give zero weight to every name not selected, so that earlier positions are closed. If the sum of positive deviations is zero or fewer than two stocks are eligible, hold nothing. Make sure floating-point rounding does not push gross exposure above 2 (for example multiply the weights by 0.999999).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekly-reversal-lehmann-1990 --match yes` (or `--match no --note "..."`)
