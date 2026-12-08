# BTC CME Weekend Gap Fill (`btc-weekend-gap-fill-delpino-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: What Survives? A Pre-registered Evaluation of 30 Crypto Perpetual-Futures Anomalies for a Small Retail Account, with Costs, Multiple Testing and Survivorship Controls (Manuel Marco Del Pino, 2026). https://doi.org/10.2139/ssrn.7745838
- Found by: ssrn (`doi:10.2139/ssrn.7745838#btc-cme-weekend-gap-fill`); text used: abstract only (no open full text)
- One of several strategies in this paper: BTC CME weekend gap fill: Each Monday, compare BTC-USD's price with its Friday-close level, standing in for the CME futures gap, and trade in the direction that would close the gap, exiting when the gap is filled or after a fixed number of days. Uses daily crypto data; the paper reports no reliable net edge.
- Model: claude-opus-5-5
- Decision: replicate. The weekend gap-fill rule needs only BTC prices: the Friday close versus the price when the CME market reopens, then a trade toward the Friday level. It can be built from Coinbase intraday BTC-USD bars. Its signal (a weekly calendar-driven reversal on BTC) is distinct from the paper's main token-unlock short entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use UTC calendar dates to identify weekdays (Friday = 4, Sunday = 6, Wednesday = 2 in Python's weekday()). Keep the Friday reference in strategy state; if the Friday session has no data, skip that week. Enter only at the Sunday 'close' call when flat. Between Monday and the Wednesday close, return 'no change' unless the gap-fill condition is met. At the Wednesday 'close' call, force the weight to 0 if a position is still open. If a Sunday entry arrives while a position from a previous week is somehow still open, close it first and then apply the new signal. The first possible trade is the first Sunday that has a valid Friday reference.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-weekend-gap-fill-delpino-2026 --match yes` (or `--match no --note "..."`)
