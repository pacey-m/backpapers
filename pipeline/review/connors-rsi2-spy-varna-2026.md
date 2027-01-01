# Connors RSI(2) Dip Buying on SPY (`connors-rsi2-spy-varna-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: The Sharpe That Forgot the Cash: Claimed versus Replicated Performance across 252 Systematic Strategies (Rajat Varna, 2026). https://doi.org/10.5281/zenodo.25781296
- Found by: openalex (`doi:10.5281/zenodo.25781296#connors-rsi-2-dip-buying-on-spy`); text used: full text (https://zenodo.org/records/25781297/files/the-sharpe-that-forgot-the-cash-varna-2026-12-30.pdf), read in memory
- One of several strategies in this paper: Connors RSI(2) dip buying on SPY: Short-term mean reversion that buys SPY when its 2-day RSI is deeply oversold in a long-term uptrend and exits on the rebound, checked daily with standard Connors parameters.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The Connors RSI(2) rule needs only daily SPY closes, and its short-term dip-buying signal differs from the Bitcoin breakout and month-end rebalancing entries already in the library. The paper does not print the parameters, so the standard Connors values are used and flagged as our choice.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.72, annual return: 0.046, annual vol: None
- Where: Section 3 table, row 16 (Connors RSI(2) SPY, S019): the author's replication, net of 5 bps per side, 1993-2026, cash earning zero; CAGR 4.6%. The same row gives 0.62 from 2016 and an outside claimed Sharpe of 0.66 (2016-2026).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, table row 16 verdict); our own choice: Daily checking and long-or-flat implementation; the paper only calls it a dip-buy sleeve on SPY.
- Rule 2: found in the paper (Abstract update paragraph, p. 1); our own choice: The paper names only the 2-period RSI; the Wilder smoothing formula is our choice.
- Rule 3: our own choice: 200-day simple moving average trend filter.
- Rule 4: our own choice: RSI(2) below 10 entry threshold and 100% position size.
- Rule 5: our own choice: Exit above the 5-day simple moving average, with no stop or time exit.
- Rule 6: found in the paper (Section 2, replication rule (iv)); our own choice: Making no change between signals and the expected share of time out of the market.

## Notes from extraction to coding
Compute RSI over all closes in the history window: seed the average gain and loss with the simple mean of the first 2 daily changes, then apply the Wilder recursion. If average gain and loss are both zero, set RSI to 50. Use strict inequalities (close > SMA200, RSI < 10, close > SMA5). Require at least 200 closes before any entry. Check only the exit when already long (including an order placed but not yet filled) and only the entry when flat, so there is no exit and re-entry on the same day. Return 'no change' when no signal fires, and do not resize an open position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review connors-rsi2-spy-varna-2026 --match yes` (or `--match no --note "..."`)
