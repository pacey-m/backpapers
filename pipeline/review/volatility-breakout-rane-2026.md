# Williams Volatility Breakout on SPY (`volatility-breakout-rane-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Legends Versus the Index: A Preregistered Backtest of Famous Traders' Published Rules (Sharven Rane, 2026). https://doi.org/10.5281/zenodo.24966072
- Found by: openalex (`doi:10.5281/zenodo.24966072#williams-volatility-breakout-on-spy`); text used: full text (https://zenodo.org/records/24966073/files/legends-vs-index.pdf), read in memory, references and proofs removed (7,275 characters)
- One of several strategies in this paper: Williams volatility breakout on SPY: Buy SPY intraday on a stop at the day's open plus 0.5 times the prior day's range, with a stop one prior range away and an exit at the first profitable open.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Table 1 states the rule in full (instrument, buy stop, protective stop, exit and size) and Table 2 reports its result as a control. It can be run on SPY with 1-minute bars, approximating the resting stop orders by frequent checks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -1.21, annual return: None, annual vol: None
- Where: Table 2, row 'Williams vol. breakout': discovery window 2000 to 2016 on daily bars, 1x costs, 1329 trades. Net cumulative return was -91% and maximum drawdown -92%.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 1, Williams volatility breakout row)
- Rule 2: found in the paper (Section 4, principle (ii) Fills); our own choice: The decision times and the one-minute fill delay are ours.
- Rule 3: found in the paper (Section 4, principle (iii) Ambiguity); our own choice: Anchoring the prior-range stop at the entry price and holding it fixed is our reading of 'Prior range stop'.
- Rule 4: found in the paper (Table 1, Williams volatility breakout row, exit column); our own choice: Defining profitable as an open above our fill price, checked from the session after entry.
- Rule 5: found in the paper (Section 5, Engine)
- Rule 6: found in the paper (Section 5, Engine); our own choice: Blocking re-entry on the day of a stop exit is our choice.

## Notes from extraction to coding
Use 1-minute bars. Decision times: "09:31", every 5 minutes "09:35" to "15:55", and "close-1". Do not decide at "close", because that order would fill at the next open.

Today's open is the open of the first regular-hours bar. The prior range is the max high minus the min low of the previous session's bars. If there is no previous session, do nothing.

For an open position, recompute the stop as entry price minus the range of the session before the entry date.

Stop check: use the lows of bars after the previous decision time, up to now. At 09:31, use today's bars so far. On the entry day, skip bars up to and including the fill minute.

Return "no change" when there is no signal, so the position is not rebalanced.

A profit exit at 09:31 fills at 09:32. A re-entry can then be decided from 09:35. Track a stop-out on the current day so there is no re-entry that day. Early-close sessions should simply use the decision times that exist.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review volatility-breakout-rane-2026 --match yes` (or `--match no --note "..."`)
