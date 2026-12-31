# Lvl BRCR: Four Reactions at Key Daily Levels (15-Minute Bitcoin and Ether) (`lvl-brcr-crypto-syed-2026`)

- Outcome: **failed** on 2026-12-31 (AI-generated, unverified)
- Paper: Lvl BRCR: Breakout, Retest, Continuation and Rejection at Key Daily Levels - An Original Intraday Strategy and Indicator: Definition and Multi-Timeframe Evaluation on NAS100 (Abdul Rasheed Syed, 2026). https://doi.org/10.5281/zenodo.24500635
- Found by: openalex (`doi:10.5281/zenodo.24500635#lvl-brcr-on-crypto-btc-and-eth-15-minute`); text used: full text (https://zenodo.org/records/24500636/files/Syed_Lvl_BRCR_Research_Paper.pdf), read in memory, references and proofs removed (1,474 characters)
- One of several strategies in this paper: Lvl BRCR on crypto (BTC and ETH, 15-minute): The same four setups, stops and level targets applied to BTC-USD and ETH-USD 15-minute bars, with daily levels taken from UTC days, the week's opening gap measured across the weekend boundary and positions closed before the end of each UTC day.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines Lvl BRCR, with all four setups, from price bars alone, so its rules can be applied unchanged to BTC-USD and ETH-USD 15-minute bars. The paper itself tests only NAS100 and S&P 500 CFDs, so crypto is our change of market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.3, Timeframe); our own choice: Applying it to BTC-USD and ETH-USD, and the 0.01 USD tick
- Rule 2: found in the paper (Section 2.1, The key levels); our own choice: Weekend days count as trading days
- Rule 3: found in the paper (Section 2.1, The key levels); our own choice: The Friday 17:00 and Sunday 18:00 New York reference times on a 24/7 market
- Rule 4: found in the paper (Section 2, Strategy Definition)
- Rule 5: found in the paper (Section 2.2, Breakout); our own choice: Arming follow-ups even when no trade is opened
- Rule 6: found in the paper (Section 2.3, Filters); our own choice: The block applies to both directions
- Rule 7: found in the paper (Section 2.2, Retest); our own choice: The breakout bar counts as one of the two closes
- Rule 8: found in the paper (Section 2.2, Continuation); our own choice: Definition of pullback and of staying clear
- Rule 9: found in the paper (Section 2.2, Rejection); our own choice: Arming condition and allowing a same-bar signal
- Rule 10: found in the paper (Section 2.3, Filters); our own choice: Signal priority order and per-instrument limits
- Rule 11: found in the paper (Section 6, Risk and Position Sizing); our own choice: The cap of 1.0 per instrument
- Rule 12: found in the paper (Section 2.4, Targets and trade management); our own choice: How the 2R target replaces or joins the furthest one
- Rule 13: found in the paper (Section 2.4, Targets and trade management); our own choice: The break-even stop takes effect from the next bar
- Rule 14: found in the paper (Section 2.3, Filters); our own choice: No entry on the 23:45 bar; re-entry allowed on an exit bar

## Notes from extraction to coding
Decision times are the 96 quarter-hour UTC closes. Convert bar times to America/New_York with pandas tz_convert; a bar belongs to the trading day that starts at the last 18:00 New York at or before the bar's start. The bar ending 23:45 New York is the one starting 23:30.

Preferably make the function stateless: replay the whole state machine (armed breakouts, blocks, rejection arms, open trade, trade counts) over enough recent bars (for example the last 5 trading days, after computing levels and ATR with extra warm-up), starting flat just after a 23:45 exit. Return 'no change' when no position changed at the current bar. Otherwise return each coin's current target weight = sign x initial weight x remaining fraction, keeping the initial weight fixed for the life of the trade.

Levels for a bar use only completed days, the current day's open and the latest completed gap. Test a bar against the levels in force on that bar. Armed states carry their level price as it was at arming, so they persist if the level name rolls to a new value at 18:00.

The 'previous close' for breakouts and rejection arming is the prior 15-minute bar's close. A rejection arm already active is not re-armed until it has signalled or been disarmed. Disarm a rejection after it signals, whether or not the trade is taken. A continuation or retest signal does not by itself disarm the breakout. Do not open trades until all ten levels exist. If a bar is missing, carry on with the bars available. A trade whose risk is zero or negative is skipped.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lvl-brcr-crypto-syed-2026 --match yes` (or `--match no --note "..."`)
