# Weekend Gap Trading on 24/7 Perpetual Price Signals (`weekend-perp-gap-signal-ludhwani-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Completing the Market-DeFi Perpetual Futures as Spanning Instruments for Traditional Assets (Himanshu Ludhwani, 2026). https://doi.org/10.67191/ijccr.6.2.2026.124-130
- Found by: openalex (`doi:10.67191/ijccr.6.2.2026.124-130`); text used: open-access PDF (https://doi.org/10.67191/ijccr.6.2.2026.124-130), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's tradable rule needs a 24/7 price from Hyperliquid perpetuals or PAXG, observed during the closure of the cash market, and used to trade that cash market's reopen. The engine cannot mix crypto pairs with ETFs or futures, has no hourly perpetual data, and the paper itself finds the rule loses money after costs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekend-perp-gap-signal-ludhwani-2026 --match yes` (or `--match no --note "..."`)
