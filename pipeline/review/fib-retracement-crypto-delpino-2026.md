# Fibonacci 61.8% Retracement Pullback Entries on BTC and ETH (`fib-retracement-crypto-delpino-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: What Survives? A Pre-registered Evaluation of 30 Crypto Perpetual-Futures Anomalies for a Small Retail Account, with Costs, Multiple Testing and Survivorship Controls (Manuel Marco Del Pino, 2026). https://doi.org/10.2139/ssrn.7745838
- Found by: ssrn (`doi:10.2139/ssrn.7745838#fibonacci-retracement-entries`); text used: abstract only (no open full text)
- One of several strategies in this paper: Fibonacci retracement entries: After a swing move in a major coin such as BTC-USD or ETH-USD, enter in the trend's direction when price retraces to a Fibonacci level (for example 61.8%), with a close-based stop and profit target. Checked daily; the paper reports no reliable net edge.
- Model: claude-opus-5-5
- Decision: replicate. The abstract lists Fibonacci retracement entries among the 30 rules tested. The rule needs only daily closes of major coins, so it can be built on BTC-USD and ETH-USD with standard swing, level, stop and target choices that we state below. It is a price-pattern trend-pullback rule on the majors, separate from the main entry's token-unlock short calendar.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep per-coin state: direction, entry date, recorded H and L. Use stored state or the engine's entry date and price. Count holding sessions as daily sessions since the entry decision date and exit when the count reaches 20. Check exits before entries; a coin that exits today may not re-enter on the same day. If H == L or data is missing in the 45-day window for a coin, skip that coin. If tH == tL, which cannot happen when the swing is at least 20%, skip. ETH-USD history starts 2017-11-09, so the first full window (46 closes including today) is available in late December 2017. Return 'no change' when neither coin has an entry or exit; otherwise return the full weight vector for both coins.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fib-retracement-crypto-delpino-2026 --match yes` (or `--match no --note "..."`)
