# Sweep, Inverted Gap and Trendline Break on Gold, Treasury and Oil ETFs (`sweep-ifvg-trendline-qqq-syed-2026`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Sweep → IFVG → Trendline Break: A Refined Three-Confirmation Intraday Strategy - Definition and Multi-Timeframe Evaluation on NAS100 (Abdul Rasheed Syed, 2026). https://doi.org/10.5281/zenodo.24442588
- Found by: openalex (`doi:10.5281/zenodo.24442588#sweep-ifvg-trendline-on-gold-treasury-and-oil-etfs`); text used: full text (https://zenodo.org/records/24442589/files/Syed_Sweep_IFVG_Trendline_Break_Research_Paper.pdf), read in memory, references and proofs removed (1,440 characters)
- One of several strategies in this paper: Sweep-IFVG-trendline on gold, Treasury and oil ETFs: The same three-confirmation long/short rule with a 2R target on 15-minute regular-hours bars of GLD, TLT and USO, taking signals in the 09:30-11:00 window.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's three-confirmation rule is fully specified and can be run unchanged on 15-minute bars of GLD, TLT and USO. Regular-hours data removes the London killzone, the early part of the New York killzone and the Asia and London levels, so it is a loose test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 8, Conclusion); our own choice: Regular-hours bars only and ETF instruments
- Rule 2: found in the paper (Section 2, Strategy Definition)
- Rule 3: found in the paper (Section 2.1, Liquidity levels); our own choice: Omission of Asia and London levels because of data
- Rule 4: found in the paper (Section 2.2, Step 1)
- Rule 5: found in the paper (Section 2.2, Step 1); our own choice: Resetting the confirmations when a sweep is replaced
- Rule 6: found in the paper (Section 2.3, Step 2)
- Rule 7: found in the paper (Section 2.4, Step 3)
- Rule 8: found in the paper (Section 2.5, signal); our own choice: Window cut to regular hours; ending a setup completed outside the window
- Rule 9: found in the paper (Section 3.3, Simulation)
- Rule 10: found in the paper (Section 2, Strategy Definition)
- Rule 11: found in the paper (Section 6, Risk and Position Sizing); our own choice: The 0.5% value
- Rule 12: found in the paper (Section 8, Proposed forward-testing protocol); our own choice: Netting overlapping trades into one position per ETF and the 2/3 NAV cap

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules ignore new signals, including opposite ones, while an ETF trade is open. The paper tests and takes every indicator signal, each with its own stop and target. Each signal should open its own trade, with per-ETF weight the signed sum of open trades' sizes (subject to the cap). (the paper: "Take or paper-trade every signal at the alert price, with the indicator’s stop")

## Notes from extraction to coding
Decision times: "09:45", "10:00", ... "15:45", "close". Replay the indicator bar by bar over the available history for each ETF, so that setups, consumed levels and the list of open trades (each with its own S, T and size) are derived deterministically. Start the replay far enough back (all available bars) so state is stable.

Each ETF can have several open trades at once. Its weight is the sum of their signed sizes, clipped to [-2/3, 2/3] after summing; the unclipped sizes stay in the list, so the weight is recomputed correctly when a trade closes. A trade that closes and a new signal on the same decision are both applied. Long and short setups are tracked independently, and if both fire on the same bar both trades are opened and netted.

Trades that the replay opened before the backtest start should not be entered late: only trades whose signal fires from the start onward count towards the weight.

Return 'no change' when no ETF has a trade opening or closing. When one ETF changes, keep the other ETFs at their current weights.

Level removal: test the sweep on a bar against the levels known before that bar (pivots confirmed by then, previous session low), then remove any level the bar traded through. A newly confirmed pivot whose low has already been undercut since the pivot bar is not an active level.

The previous-session level resets each day. Equal-lows uses the ATR of the current bar. Early-close days simply have fewer bars.

USO had a reverse split in 2020; use adjusted bars so that levels stay consistent within the window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sweep-ifvg-trendline-qqq-syed-2026 --match yes` (or `--match no --note "..."`)
