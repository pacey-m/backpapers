# Narrow-Box Opening-Range Breakout on Crypto (New York Open) (`orb-narrowbox-crypto-klinger-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Opening-Range Breakouts Across 29 Markets: Out-of-Sample Evidence and the Same-Bar Ambiguity Bias in Intraday Backtests (Walter Klinger, 2026). https://doi.org/10.5281/zenodo.25252521
- Found by: openalex (`doi:10.5281/zenodo.25252521#narrow-box-opening-range-breakout-on-crypto`); text used: full text (https://zenodo.org/records/25252522/files/ORB_29_markets_same_bar_bias_Klinger_2026.pdf), read in memory, references and proofs removed (823 characters)
- One of several strategies in this paper: Narrow-box opening-range breakout on crypto: The same narrow-box stop-order breakout (quarter-ATR stop, 4R target) on BTC-USD, ETH-USD and LTC-USD, with the box set on the first 30 minutes of the UTC day and positions closed at 24:00 UTC. This is our extension to another asset class; the paper does not test crypto.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's surviving rule, a narrow-box stop-order breakout with a quarter-ATR stop and 4R target, needs only intraday prices and can be applied to BTC, ETH and LTC. The paper does not test crypto, so this carries the authors' rule to another market and keeps their New York 9:00-9:30 box, not a UTC-day box.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.2, Finalists table (Nasdaq 100 row); New York anchor in Section 3.1); our own choice: Applying it to crypto on all calendar days, weekends included.
- Rule 2: found in the paper (Section 3.1, Rule space table); our own choice: Simple average of true range over completed UTC days.
- Rule 3: found in the paper (Section 5, p. 7); our own choice: The definition of narrow: width ratio below its 20-day median.
- Rule 4: found in the paper (Section 5, The same-bar ambiguity bias); our own choice: 5-minute checks, skipping bars that touch both edges, one trade per day and the order cancellation time.
- Rule 5: found in the paper (Section 4.2, Finalists table (Nasdaq 100 row)); our own choice: Checking the stop and target every 5 minutes instead of using resting orders.
- Rule 6: found in the paper (Section 3.1, Rule space table); our own choice: Choosing the session close (16:00 New York) as the exit of the finalist.
- Rule 7: found in the paper (Section 3, Method, Costs); our own choice: Risking 0.25% of NAV per trade and the 0.66 cap per coin.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules set the box at 09:00-09:30 New York and cancel orders and exit at 16:00 New York. This entry is defined as the crypto extension with the box on the first 30 minutes of the UTC day and exit at 24:00 UTC. Use a 00:00-00:30 UTC box, check from 00:35, and cancel and close at 24:00 UTC.

## Notes from extraction to coding
Decision times are in UTC: every 5 minutes from 13:35 to 21:00, which covers both daylight-saving regimes. Work out the New York offset from the date (US DST runs from the second Sunday of March to the first Sunday of November) and ignore calls outside 09:35-16:00 New York time.

Use 1-minute bars if the engine allows it with 5-minute decision times, so that the first-touched edge can be found. Otherwise use 5-minute bars and skip the day when the first touching bar touches both edges.

Only bars starting at or after 09:30 New York time can trigger an entry. A touch means high >= box high or low <= box low.

Skip a coin for the day if the box has missing data (fewer than about 80% of its minutes) or if fewer than 14 prior days for the ATR or 20 prior boxes are available. The 20-box median excludes today.

At 16:00 New York time send weight 0. Each coin keeps its own state; return the current weights of the other coins unchanged, or 'no change' when nothing happens. Do not re-enter a coin after an exit on the same day. With 1-minute bars, start the stop and target check from the bar after the triggering bar, except that a stop touched within the triggering bar also counts.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review orb-narrowbox-crypto-klinger-2026 --match yes` (or `--match no --note "..."`)
