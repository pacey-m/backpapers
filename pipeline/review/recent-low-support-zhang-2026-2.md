# Recently Set 20-Day Low as Support, Next-Session Open to Close (`recent-low-support-zhang-2026-2`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Testing the Premises Behind Popular Technical-Analysis Scripts under Pre-Registration (Henry Zhang, 2026). https://arxiv.org/abs/2612.02302
- Found by: arxiv (`arxiv:2612.02302#recent-20-day-low-support`); text used: full text (https://arxiv.org/html/2612.02302), read in memory, references and proofs removed (1,638 characters)
- One of several strategies in this paper: Recent 20-day low support: Daily, go long for one session any name trading within 2% of a 20-day low that was set recently.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests this rule as premise P4 (recency-weighted support) on US ETFs and large stocks, and it can be computed from daily price bars. The paper reports it as refuted, and only IBIT has to be left out.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1 and Section 2); our own choice: IBIT is excluded because of its short history.
- Rule 2: found in the paper (Section 2.1, P4); our own choice: Using the daily low price rather than the lowest close.
- Rule 3: found in the paper (Section 4.1, units error paragraph); our own choice: Counting the decision session as 0 and using the latest of tied lows.
- Rule 4: found in the paper (Section 2.1, P4); our own choice: Measuring the distance from the closing price to the low.
- Rule 5: found in the paper (Section 2); our own choice: Equal weighting among qualifying names as a portfolio, and the exit order placed one minute before the close.

## Notes from extraction to coding
Use rebalance I with decision times "close" (evaluate signals; orders fill at the next session's open) and "close-1" (return zero weights; fills at the close). Use daily bars, or aggregate intraday bars into one bar per session with its low and close. At the "close" call the current session's bar is included. Require 20 sessions of history for a name before it can qualify. Prices must be split-adjusted, since several names split during the sample. 'Sessions since the low' = index of the decision bar minus index of the latest bar equal to the 20-bar minimum low. A name that qualifies on consecutive days is sold at the close and bought again at the next open; do not carry it overnight. Early-close days follow the same close / close-1 logic.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review recent-low-support-zhang-2026-2 --match yes` (or `--match no --note "..."`)
