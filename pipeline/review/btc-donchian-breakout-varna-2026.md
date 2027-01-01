# Bitcoin 20/10 Donchian Channel Breakout (`btc-donchian-breakout-varna-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: The Sharpe That Forgot the Cash: Claimed versus Replicated Performance across 252 Systematic Strategies (Rajat Varna, 2026). https://doi.org/10.5281/zenodo.25781296
- Found by: openalex (`doi:10.5281/zenodo.25781296#bitcoin-donchian-20-10-breakout`); text used: full text (https://zenodo.org/records/25781297/files/the-sharpe-that-forgot-the-cash-varna-2026-12-30.pdf), read in memory
- One of several strategies in this paper: Bitcoin Donchian 20/10 breakout: Go long BTC-USD when it closes above its prior 20-day high and exit to cash when it closes below its prior 10-day low, checked daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A Bitcoin channel breakout needs only daily BTC-USD closes. It is a different signal on a different asset from the library's SPY/TLT month-end fade, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.15, annual return: None, annual vol: None
- Where: Section 3, table row 15 (S230): the author's replication of BTC Donchian 20/10, net of 25 bps costs, since 2014 (maximum drawdown -56.7%). The same row gives a Sharpe of 0.45 since 2024.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, table row 15 (S230)); our own choice: Daily decision at the 24:00 UTC close; BTC-USD as the price series.
- Rule 2: found in the paper (Section 3, table row 15 (S230)); our own choice: The paper gives only the 20/10 name; using closes and excluding day t are our choices.
- Rule 3: found in the paper (Section 3, table row 15 (S230)); our own choice: Strict close-above entry and 100% weight are not stated in the paper.
- Rule 4: found in the paper (Section 2, replication rules (iv)); our own choice: The close-below-10-day-low exit and long-only position are the conventional reading of the rule's name.
- Rule 5: our own choice: Holding between signals with no extra filters, and the estimate of time in cash, are ours.

## Notes from extraction to coding
To get the position state deterministically, replay the available close history in date order, starting flat and applying the entry and exit tests at each day that has at least 20 prior closes. Return weight 1.0 if the final state is long and 0 otherwise. This also covers the first decision, which may therefore start long after an earlier breakout. Use closes up to t-1 for both channels and compare the close of t with them, using strict inequalities. A lookback window of a few hundred days is plenty.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-donchian-breakout-varna-2026 --match yes` (or `--match no --note "..."`)
