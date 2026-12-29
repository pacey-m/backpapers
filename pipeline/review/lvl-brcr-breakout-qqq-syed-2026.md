# Lvl BRCR: Four Price Reactions at Key Daily Levels (15-Minute QQQ and SPY) (`lvl-brcr-breakout-qqq-syed-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Lvl BRCR: Breakout, Retest, Continuation and Rejection at Key Daily Levels - An Original Intraday Strategy and Indicator: Definition and Multi-Timeframe Evaluation on NAS100 (Abdul Rasheed Syed, 2026). https://doi.org/10.5281/zenodo.24500635
- Found by: openalex (`doi:10.5281/zenodo.24500635`); text used: full text (https://zenodo.org/records/24500636/files/Syed_Lvl_BRCR_Research_Paper.pdf), read in memory, references and proofs removed (1,474 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The four setups, levels, stops and targets are fully defined from price bars, so they can be run intraday on QQQ and SPY as proxies for the NAS100 and S&P 500 CFDs. The earlier entry kept only breakouts on QQQ and left out three setups and the second market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, p. 5); our own choice: QQQ and SPY as proxies, regular hours only
- Rule 2: found in the paper (Section 5.3, p. 9); our own choice: decision times and close-1 flattening
- Rule 3: found in the paper (Section 2.1, p. 3); our own choice: regular-hours prices for the daily values, open and gap
- Rule 4: found in the paper (Section 2, p. 3); our own choice: tick size of 0.01 USD
- Rule 5: found in the paper (Section 2.2, p. 4); our own choice: arming follow-ups even when the breakout is not traded
- Rule 6: found in the paper (Section 2.3, p. 4); our own choice: blocking both directions
- Rule 7: found in the paper (Section 2.2, p. 4); our own choice: counting the breakout bar as one of the two closes
- Rule 8: found in the paper (Section 2.2, p. 4); our own choice: definition of the pullback and of the breakout extreme
- Rule 9: found in the paper (Section 2.2, p. 4); our own choice: previous close defines the original side
- Rule 10: found in the paper (Section 2.3, p. 4); our own choice: priority between simultaneous signals
- Rule 11: found in the paper (Section 6, p. 9); our own choice: cap of 1.0 per symbol
- Rule 12: found in the paper (Section 2.4, p. 5)
- Rule 13: found in the paper (Section 2.4, p. 5); our own choice: bar-close checking and break-even effective from the next bar
- Rule 14: found in the paper (Section 2.3, p. 5); our own choice: flattening at close-1 and daily reset of states

## Notes from extraction to coding
Decision times are 09:45 to 15:45 every 15 minutes, plus "close-1". On half days, skip times after the early close; close-1 still flattens. At close-1 do not evaluate signals. The 09:45 decision sees the first bar of the day.

The previous bar for the first bar of a session is the last bar of the prior session, for both the close condition and the true range. Levels require three prior sessions. In a holiday week the gap uses the first session of the week and the last session of the previous week.

State (armed breakouts, sweeps, blocks, position, targets, stop) can be rebuilt deterministically by replaying today's bars, but it must agree with the positions actually held. Keep it per symbol and per level, separately for long and short.

A breakout bar cannot also be its own retest or continuation. A sweep's extreme includes the reclaim bar. If a sweep is abandoned, a new one needs a previous close back on the original side.

After partial exits, the weight is the original weight times the remaining fraction. Return 'no change' when neither symbol has an entry or exit. When one symbol changes, keep the other at its existing target weight. An exit and a new entry on the same bar are allowed (net the weights). Stops and targets are first checked on the bar after the signal bar. Targets use the levels known at entry and stay fixed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lvl-brcr-breakout-qqq-syed-2026 --match yes` (or `--match no --note "..."`)
