# Turn of the Month on Major Equity Index ETFs (Retail CFD Re-test) (`tom-index-cfd-radev-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: What Survives at a Retail Broker? Four Published Trading Anomalies Re-tested on CFD Data with Spread, Commission and Overnight Financing (Vladimir Radev, 2026). https://doi.org/10.2139/ssrn.7772040
- Found by: ssrn (`doi:10.2139/ssrn.7772040#turn-of-the-month`); text used: abstract only (no open full text)
- One of several strategies in this paper: Turn of the month: Calendar rule on index ETFs (for example SPY and major country ETFs): long from the last trading day of each month through the third trading day of the next month, cash otherwise. Daily rebalance.
- Model: claude-opus-5-5
- Decision: replicate. The turn-of-the-month rule needs only a trading calendar and daily closes, so it can be tested on US-listed ETFs that proxy the broker's index CFDs. It is a calendar effect on equity indices, so it is distinct from the paper's main short-term reversal entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The rule needs the position of the *next* session within its month, including whether it is the second-to-last or last trading day. That requires knowledge of future NYSE sessions. If the engine exposes the session calendar, use it. Otherwise build one with pandas business days minus NYSE holidays: New Year's Day, MLK Day, Presidents Day, Good Friday, Memorial Day, Juneteenth from 2022, Independence Day, Labor Day, Thanksgiving and Christmas, with weekend observance rules; this calendar is deterministic. Count trading days from the end of the month for days -1 and -2, and from the start of the month for days +1 and +2. For the first decision date, apply the same rule. If the last available history date is near a month boundary, still compute positions from the calendar, not from price history. If any ETF has a missing price on a date, give equal weights across the ETFs that have prices.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-index-cfd-radev-2026 --match yes` (or `--match no --note "..."`)
