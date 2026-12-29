# Noise-Area Intraday Momentum on SPY and QQQ (`noise-area-momentum-elangovan-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Predictable but Not Tradeable: A Pre-Registered Test of Retail Trading Strategies on US Stocks, Futures and Options, 2016–2026 (Shanmugam Elangovan, 2026). https://doi.org/10.5281/zenodo.25451118
- Found by: openalex (`doi:10.5281/zenodo.25451118#noise-area-intraday-momentum`); text used: full text (https://zenodo.org/records/25451119/files/Predictable_but_Not_Tradeable.pdf), read in memory, references and proofs removed (948 characters)
- One of several strategies in this paper: Noise-area intraday momentum: The Zarattini, Aziz and Barbon rule the paper tests: trade intraday in the direction of a price break out of the recent typical range for that time of day, and close by the end of the day. Use SPY and QQQ with intraday rebalancing; the paper also runs it on ES and NQ futures.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests the Zarattini-Aziz-Barbon noise-area intraday momentum rule on QQQ and on ES/NQ futures, and it can be run on SPY and QQQ with intraday bars. The paper does not restate the rule, so its details come from the cited original as our own choice.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.48, annual return: None, annual vol: None
- Where: Section 5, 'Closest calls': holdout (2024 to Nov 2026) Sharpe of the noise-area rules on ES and NQ futures together, after costs. No Sharpe is given for the SPY/QQQ ETF version.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5, Closest calls); our own choice: Using SPY alongside QQQ, the 50% slice per ETF, no leverage and 1-minute bars
- Rule 2: found in the paper (Section 5, Closest calls); our own choice: The move definition, 14-session window and simple average; the paper only cites the original rule
- Rule 3: our own choice: The whole band construction, including the gap adjustment with the previous close
- Rule 4: our own choice: The whole VWAP definition
- Rule 5: our own choice: Half-hourly decision times, entry conditions, trailing exit and reversal
- Rule 6: our own choice: Flattening one minute before the close

## Notes from extraction to coding
Decision times: "10:00", "10:30", ..., "15:30" and "close-1". Use 1-minute bars. The price at a decision time is the close of the last completed 1-minute bar at that time, with no look-ahead. Today's open is the open of the first regular-hours bar. The previous close is the last regular-hours close of the prior session; if the bars are unadjusted for dividends and the dividend is not available, use the raw close. The history must hold at least 14 complete prior sessions, plus the current one; before that, stay flat. If some of the 14 sessions lack a given time (early close or missing bars), average over those that have it, using the last bar at or before that time within that session if it was trading, and require at least 10 values (our choice). Comparisons are strict. To avoid small drift trades, return 'no change' when both ETFs' target signs equal the current position signs. When either changes, return both target weights. At close-1 return zero for both. On early-close days, decision times after the close do not apply, and close-1 must still flatten.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review noise-area-momentum-elangovan-2026 --match yes` (or `--match no --note "..."`)
