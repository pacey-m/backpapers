# NASDAQ 5-Day Moving Average Long-Short Rule (`ma-nasdaq-ren-2024`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Normality of the T-tests for Buy and Sell Days from Moving Average Trading Rules on the NASDAQ (Ren Luh-Yu, Peter Ren, 2024). https://doi.org/10.56801/jmasm.v23.i1.14
- Found by: openalex (`doi:10.56801/jmasm.v23.i1.14`); text used: full text (https://jmasm.com/index.php/jmasm/article/download/1181/1210), read in memory, references and proofs removed (3,438 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states ten moving-average Buy/Sell rules on the NASDAQ and reports the mean returns on Buy and Sell days, and the signal needs only daily closes. It is built as a loose copy, because the paper states no positions and its same-day return measurement cannot be traded.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, Introduction (list of popular trading rules))
- Rule 2: found in the paper (Section 1, Introduction, before equation (1))
- Rule 3: found in the paper (Section 1, Introduction); our own choice: Long on Buy days and short on Sell days at 100% of NAV; the paper states no positions.
- Rule 4: our own choice: Execution at the next session's close and holding until the signal changes.

## Notes from extraction to coding
Compute the average from the ^IXIC column only: the last 5 non-missing closes, including the decision date. Use >= for the Buy condition, so a tie is a Buy. Until 5 closes exist, hold nothing. If today's ^IXIC close is missing, return no change. Give weights for ONEQ only (^IXIC is 0). The first decision opens the position directly from cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma-nasdaq-ren-2024 --match yes` (or `--match no --note "..."`)
