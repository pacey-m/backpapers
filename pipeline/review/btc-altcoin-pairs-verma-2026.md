# Bitcoin-versus-Coin Pairs Trading (`btc-altcoin-pairs-verma-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: The Cost of Waiting When Mean Reversion Fails to Pay What Investors Capture after Execution and Costs (Ajay Kumar Verma, Shravya Barkam, 2026). https://arxiv.org/abs/2612.49486
- Found by: arxiv (`arxiv:2612.49486#bitcoin-versus-altcoin-pairs`); text used: full text (https://arxiv.org/html/2612.49486), read in memory, references and proofs removed (5,041 characters)
- One of several strategies in this paper: Bitcoin versus altcoin pairs: The same 60-day score rule (enter beyond 2, exit at zero, two-year return hedge) on nine pairs of Bitcoin against another large cryptocurrency of January 2018, such as ETH, XRP, BCH, ADA, LTC, XLM, NEO or EOS, with daily rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper applies its fully specified pairs rule to nine pairs of Bitcoin against another large coin and reports the result per trade. The text does not name the coins, so we reconstruct the list, and Dash stands in for IOTA, whose available price history is too short.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2); our own choice: The names of the nine coins, including DASH in place of IOTA.
- Rule 2: found in the paper (Section 3.2 (two years of prices for the first hedge) and Section 3.3); our own choice: Intercept, minimum of 300 visible returns, positive h, truncation to the visible history, and the 1 January 2020 date implied by our coin histories.
- Rule 3: found in the paper (Section 3.3, Equation (2)); our own choice: Sample standard deviation.
- Rule 4: found in the paper (Section 3.3)
- Rule 5: found in the paper (Section 3.3); our own choice: Falling back to the current year's hedge when fewer than 90 returns of the signal-year window are visible.
- Rule 6: found in the paper (Section 7.3, Table 8 note); our own choice: Applying the equal split to the nine coin pairs, and leaving positions unchanged on days without a signal.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules let a pair trade once 300 hedge returns exist (called our choice), so trading starts in 2019 on roughly 14 months of data. The paper estimates the first hedge from two years for all pairs except spot crypto funds. Require two full preceding years of coin history before the first signal, as far as the engine's window allows. (the paper: "from six months of prices, compared with two years for all other pairs")

## Notes from extraction to coding
Open no new position on any signal day before 2020-01-01. This is a fixed date, because the 700-day window cannot show whether the earlier years are fully covered. State per pair can be read from the coin position, since each coin belongs to only one pair: its sign gives the direction, and its entry date (execution day) minus one day is the signal day, whose year sets h. Do not infer state from the netted Bitcoin position. While an order is pending, do not issue a second one. Open pairs keep the h of their signal day's year, recomputed from the visible returns of that year's two preceding years (fall back to the current year's h below 90 returns). Start the 60-day window only where both coins have prices. Skip a pair on a day with a missing price or zero standard deviation, and keep an open position in that case. Return 'no change' when no pair has a new entry or exit signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-altcoin-pairs-verma-2026 --match yes` (or `--match no --note "..."`)
