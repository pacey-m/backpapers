# Commodity ETFs: Long Overnight, Reversal by Day (`commodity-etf-overnight-wu-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Overnight and Daytime Returns in Commodity ETFs: Do Session Anomalies Survive Trading Costs and Multiple Testing? (Zhefan Wu, Eugene Pinsky, 2026). https://doi.org/10.3390/commodities5040026
- Found by: openalex (`doi:10.3390/commodities5040026`); text used: full text (https://www.mdpi.com/2813-2432/5/4/26/pdf), read in memory, references and proofs removed (12,500 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests explicit session-by-session trading rules on nine US-listed commodity ETFs that we can trade at the open and close. Long overnight with same-session reversal by day is the rule the authors use as their worked example throughout, so it replaces the overnight-only reading taken from the abstract.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, ETF universe); our own choice: Equal 1/9 weights in one combined portfolio; the paper evaluates each fund separately.
- Rule 2: found in the paper (Section 3.2, session boundaries)
- Rule 3: found in the paper (Section 4.1, session-level position rules); our own choice: Choice of the Long/Reversal pair as the main strategy; decision one minute before the close.
- Rule 4: found in the paper (Section 4.1, session-level position rules)
- Rule 5: found in the paper (Section 4.1, below Equation (8))
- Rule 6: found in the paper (Section 1, Introduction (ledger description))
- Rule 7: our own choice: Zero daytime weight when the signal session lacks a valid open or close.

## Notes from extraction to coding
Use rebalance I with two decision times: "close-1" and "close". At "close-1" (fills at the close) return +1/9 for every ETF. At "close" (fills at the next session's open) return -sign(close/open - 1)/9 for each ETF, using the completed session of that same day: the open of the first regular-hours bar and the close of the last one. One bar per day is enough if it is complete at the "close" decision. Both prices come from the same day, so split and dividend adjustment does not change the ratio. Always return explicit weights at both times so positions are rebalanced to target; do not return 'no change'. Thin funds (DBE, DBP, DBB) may have no trade in the first minute: take the first available bar's open as the session open. On the very first day, the first position is whichever decision comes first; no earlier history is needed beyond one session. Early-close days are handled by the close-relative times.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-etf-overnight-wu-2026 --match yes` (or `--match no --note "..."`)
