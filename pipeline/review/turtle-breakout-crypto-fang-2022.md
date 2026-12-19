# Turtle-Style Channel Breakout on a Crypto Basket (`turtle-breakout-crypto-fang-2022`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Cryptocurrency trading: a comprehensive survey (Fan Fang, Carmine Ventre, Michail Basios, Leslie Kanthan, David Martínez‐Rego, Fan Wu, Lingbo Li, 2022). https://doi.org/10.1186/s40854-021-00321-6
- Found by: openalex (`doi:10.1186/s40854-021-00321-6`); text used: open-access PDF (https://jfin-swufe.springeropen.com/counter/pdf/10.1186/s40854-021-00321-6), read in memory, cut to the first 200,000 of 210,913 characters
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. This is a survey, but it describes a testable rule, the Turtle-style breakout system for cryptocurrencies. Closing prices of crypto pairs are enough to implement it, so I implemented that rule with standard parameters filled in.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep a per-coin long/flat state across days (the engine passes entry info or state can be inferred by replaying the rule on the visible window). Simplest robust approach: replay the state machine over the available history for each coin from its first valid date, then read today's state. Channel highs/lows exclude the current day. Cash is the leftover.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review turtle-breakout-crypto-fang-2022 --match yes` (or `--match no --note "..."`)
