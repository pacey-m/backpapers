# Noise-Band Intraday Momentum on Bitcoin (`noise-band-btc-taylor-casamayor-2026`)

- Outcome: **failed** on 2026-12-29 (AI-generated, unverified)
- Paper: Do Popular Day-Trading Strategies Work (Taylor-Casamayor, 2026). https://doi.org/10.5281/zenodo.25508780
- Found by: openalex (`doi:10.5281/zenodo.25508780#noise-band-intraday-momentum-on-bitcoin`); text used: full text (https://zenodo.org/records/25508781/files/Do%20Popular%20Day-Trading%20Strategies%20Work.pdf), read in memory, references and proofs removed (3,177 characters)
- One of several strategies in this paper: Noise-band intraday momentum on Bitcoin: The noise-band breakout applied intraday to BTC-USD on the 24-hour UTC session, a market the paper also checked.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper gives its noise-band momentum rule with concrete parameters and says it was also tested on bitcoin, where it failed. The rule needs only intraday prices, which exist for BTC-USD.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 'The one that survived: intraday momentum', weak points); our own choice: UTC-day session, every-minute evaluation grid
- Rule 2: found in the paper (Section 'The one that survived: intraday momentum'); our own choice: 00:00 UTC open, 1-minute bar close as the price, and 20 full days required
- Rule 3: found in the paper (Section 'The one that survived: intraday momentum'); our own choice: previous day's close defined as the last price before 00:00 UTC
- Rule 4: found in the paper (Section 'The one that survived: intraday momentum'); our own choice: mapping of the times to the UTC day and ignoring signals while a position is open
- Rule 5: found in the paper (Section 'The one that survived: intraday momentum'); our own choice: stop taken as exactly 0.17% of the entry price
- Rule 6: found in the paper (Section 'Limitations'); our own choice: exit at market one minute after the decision, no re-entry at the same check
- Rule 7: found in the paper (Section 'The one that survived: intraday momentum'); our own choice: close time of 24:00 UTC
- Rule 8: found in the paper (Section 'Data and costs'); our own choice: 100% of NAV per trade

## What a second reading of the paper found
Sent back for correction before the code was written.

- Stops and targets are checked only every 5 minutes, labelled "our choice", then filled a minute later. The paper models fills from 1-minute bars. With 0.17% stops on bitcoin this changes exit prices and re-entries. Check stops and targets on every 1-minute bar; keep half-hour entry checks. (the paper: "my fills were modeled from 1-minute bars")

## Notes from extraction to coding
Use 1-minute bars with decision times every minute from "00:01" to "23:58" plus "close-1" (23:59). Entries are allowed only when the minute is 00 or 30, from 00:30 to 23:30, so compute the band only at those times. On other minutes, return 'no change' at once when flat, and check only the stop and target when a position is open. The average for time t uses the same time t on each of the prior 20 days, with each day's own 00:00 open. If some of those bars are missing, use the available ones if there are at least 15, otherwise give no signal. Keep a per-date count of entries, reset at each new UTC day. For stop and target checks use only bars after the entry fill and the engine's recorded entry price. If a minute bar is missing, check all bars since the previous evaluation. Comparisons for entry are strict (above or below the line). Between decisions that change nothing, return 'no change' so the position is not rebalanced.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review noise-band-btc-taylor-casamayor-2026 --match yes` (or `--match no --note "..."`)
