# Five-Minute Opening-Range Breakout on the Most Active Names (Stocks in Play) (`orb-stocks-in-play-elangovan-2026`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: The Opening-Range Breakout on Stocks in Play: The Edge Is Real, the Profits Are Not (Shanmugam Elangovan, 2026). https://doi.org/10.5281/zenodo.25454711
- Found by: openalex (`doi:10.5281/zenodo.25454711`); text used: full text (https://zenodo.org/records/25454712/files/Opening_Range_Breakout_Stocks_in_Play.pdf), read in memory, references and proofs removed (436 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's rules are fully stated and need only intraday prices and volume. Its point-in-time list of all US stocks cannot be used intraday here, so the rules are tested as a loose proxy on a fixed set of liquid equity ETFs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.86, annual return: 0.521, annual vol: None
- Where: Section 3 table, row 'Settled from individual trades': full US stock list, 2016-2023, 4x leverage cap, commission only (no spread or slippage). The paper gives no Sharpe ratio net of spreads; with real costs it reports a loss of nearly all capital, so this figure is not comparable with a net-of-cost result.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Rules, p. 2); our own choice: ATR as a simple mean over the previous 14 sessions, excluding today
- Rule 2: found in the paper (Section 2, Rules, p. 2)
- Rule 3: found in the paper (Section 2, Rules, p. 2)
- Rule 4: found in the paper (Section 2, Rules, p. 2)
- Rule 5: found in the paper (Section 2, Rules, p. 2); our own choice: Five-minute trigger checks, one-minute fill delay and one trade per instrument per day
- Rule 6: found in the paper (Section 2, Rules, p. 2); our own choice: Cap of 10% of NAV per position, from the engine's gross limit of 2
- Rule 7: found in the paper (Section 2, Rules, p. 2); our own choice: Stop checked on completed five-minute bars
- Rule 8: found in the paper (Section 1, Introduction, p. 1); our own choice: Exit decision one minute before the close

## Notes from extraction to coding
Use 5-minute bars. Decision times: 09:35, then every 5 minutes through 15:55, then 'close-1'. At 09:35 only select names and store nothing that cannot be recomputed from today's bars; place no order. Build daily high, low, close and volume from regular-hours bars. True range = max(high - low, |high - previous close|, |low - previous close|). Skip an instrument that lacks 14 prior sessions (15 for the previous close) or today's 09:30 bar. Break ties in relative volume by ticker order.

Trigger bars are those starting at or after 09:35 and completed by the decision time. Enter at the first decision time at which the trigger has occurred, even if price has since moved back. If the instrument has no position but its trigger occurred at an earlier decision time today, it has already been traded: do not re-enter.

Use the engine's recorded entry price for the stop and the size where available. When sizing at the decision time, use the latest close as the entry price estimate. Only bars starting after the entry decision count for the stop. Leave open positions' weights unchanged (no resizing of drifted weights). Skip decision times that fall after an early close; 'close-1' must flatten everything on half days too.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review orb-stocks-in-play-elangovan-2026 --match yes` (or `--match no --note "..."`)
