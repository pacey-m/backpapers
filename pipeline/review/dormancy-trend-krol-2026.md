# Momentum plus Dormancy-Filtered Turtle Breakouts (S&P 500, Gold, Oil) (`dormancy-trend-krol-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Steretic Logic as a Risk Filter for Trend-Following Trading Systems: Gains over Classical Rules and Limits of the Theory (Oleksandr Krol, 2026). https://doi.org/10.5281/zenodo.24969583
- Found by: openalex (`doi:10.5281/zenodo.24969583`); text used: full text (https://zenodo.org/records/24969584/files/sl_markets.pdf), read in memory, references and proofs removed (1,648 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a momentum plus filtered-breakout portfolio with its lookbacks, dormancy threshold, stop, exit and risk per trade. It can be copied on three of its five markets (S&P 500, gold, WTI oil) with ETFs whose daily high-low bars give the true ATR; Bitcoin and Ether cannot share a universe with them.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.03, annual return: 0.231, annual vol: None
- Where: Table 3 (also Table 1), row M + TS portfolio, 2018–2026, after costs, on five instruments including BTC and ETH, so not the same universe as ours. The same row for 2000–2017 shows Sharpe 0.64 and annual return 8.7%.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2); our own choice: Only three of the five markets, as ETFs; decision at the close and fill at the next open.
- Rule 2: found in the paper (Section 4, Strategies); our own choice: Simple averaging of true range.
- Rule 3: found in the paper (Section 4, Strategies); our own choice: Month-end measurement and monthly review.
- Rule 4: found in the paper (Section 4, Strategies); our own choice: The scaling that makes a 2N move equal 1% of NAV.
- Rule 5: found in the paper (Section 4, Strategies); our own choice: High/low trigger, next-open fill, no pyramiding, and no entry on two-sided days.
- Rule 6: found in the paper (Section 2); our own choice: Measuring both ATRs through the session before the breakout.
- Rule 7: found in the paper (Section 4, Strategies); our own choice: Triggers read from daily high/low, exits filled at the next open, N fixed at entry.
- Rule 8: found in the paper (Section 4, Costs and accounting); our own choice: Reference close used for sizing and weight held fixed.
- Rule 9: found in the paper (Section 2); our own choice: Adding the sleeve weights and capping gross exposure at 2.

## Notes from extraction to coding
Use one-bar-per-day intraday data with the decision time "close".

Rebuild the breakout sleeve's state on each call by replaying the available daily bars per ETF, so it does not depend on the netted position's entry date or price. In the replay, the entry price is the open of the session after the signal, and the stop is that price minus or plus 2N.

Stop and 20-day exit checks start on the entry session itself. If a trade exits, a new breakout can be signalled from the following session.

Start the replay flat, with enough warm-up (at least 101 bars for ATR100 plus the previous close). Bars must be split-adjusted consistently, because USO had a 1:8 reverse split in 2020.

Momentum uses the most recent completed month-end. On the month-end session itself, use that day's close. No momentum position is taken until 12 earlier month-ends are available. If the history begins in 2016, that is early 2017.

Weights are targets as fractions of NAV. Return unchanged weights (or no change) on days with no new entry, exit or month-end, so that fixed sizes are not traded daily. Apply the gross cap only when targets change.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dormancy-trend-krol-2026 --match yes` (or `--match no --note "..."`)
