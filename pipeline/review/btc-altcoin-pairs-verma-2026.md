# Bitcoin versus Altcoin Pairs Trading (`btc-altcoin-pairs-verma-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: The Cost of Waiting When Mean Reversion Fails to Pay What Investors Capture after Execution and Costs (Ajay Kumar Verma, Shravya Barkam, 2026). https://arxiv.org/abs/2612.49486
- Found by: arxiv (`arxiv:2612.49486#bitcoin-versus-altcoin-pairs`); text used: full text (https://arxiv.org/html/2612.49486), read in memory, references and proofs removed (5,041 characters)
- One of several strategies in this paper: Bitcoin versus altcoin pairs: The same 60-day score rule (enter beyond 2, exit at zero, two-year return hedge) on nine pairs of Bitcoin against another large cryptocurrency of January 2018, such as ETH, XRP, BCH, ADA, LTC, XLM, NEO or EOS, with daily rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The 60-day score rule on Bitcoin against other large coins needs only daily crypto closes, and it trades different instruments from the sector and industry ETF entry, so its returns are distinct.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2); our own choice: the identity of the nine coins, including DASH in place of IOTA
- Rule 2: found in the paper (Table 2, Updates); our own choice: the July to December window of the previous year, the 150-return minimum and the positive-slope condition
- Rule 3: found in the paper (Table 2, Signal); our own choice: sample standard deviation
- Rule 4: found in the paper (Section 3.3)
- Rule 5: found in the paper (Section 3.3); our own choice: the 15 May closing of trades carried from the previous year
- Rule 6: found in the paper (Table 8 note); our own choice: applying the equal split to the nine coin pairs; resetting targets only when a pair trades

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules take EOS, NEO and DASH but omit NEM and IOTA, which by my recollection of January 2018 market values ranked among the nine largest non-Bitcoin coins. Select strictly by that ranking (Frankel's list): include XEM and IOTA, dropping EOS and whichever of NEO or DASH ranks lower. (the paper: "with the nine other coins that were the largest in January 2018")
- Rules force every position closed on 30 December and restart flat. The paper applies year-end closing only to the Section 7.3 equity-pair strategies; coin-pair trades run until the gap meets its average. Keep open positions across New Year, with their entry hedge, until the exit signal. (the paper: "The strategies of Section 7.3 close all positions at the end of the year.")

## Notes from extraction to coding
Take each pair's state from the engine's current positions, not from a replay. Each altcoin belongs to exactly one pair, so the sign of the coin's position gives the side (positive = long coin, short BTC) and its entry date gives the trade. The signal day is the day before the entry date, and the trade's h is the h of the signal day's calendar year. Ignore the BTC position for state, since it is the net of all pairs. A flat coin means a flat pair; do not close and reopen the same pair in one call.

The h of year Y-1 needs closes from 1 July of year Y-2, which is inside a window of about 700 days until 15 May of year Y. From 15 May, close any position whose signal day was in an earlier year. If that h cannot be computed earlier for any reason, close the position.

When any pair opens or closes, return the full target vector, with every open pair sized using its own trade's h. Otherwise return no change.

If a coin has no price on day t, or its close has been identical for 5 or more consecutive days (a dead or stale series), take no new signal and close any open position in that pair. Skip days with missing values in the 60-day window and require at least 55 valid values. A zero standard deviation gives no signal. Do not forward-fill a dead series into the regression.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-altcoin-pairs-verma-2026 --match yes` (or `--match no --note "..."`)
