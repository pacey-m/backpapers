# Tokenization Leaders Minus Bitcoin Spread (`tokenization-leaders-minus-btc-krause-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: Wall Street Kept the Blockchain. Bitcoin Kept the Roller Coaster (David Krause, 2026). https://doi.org/10.2139/ssrn.7716180
- Found by: ssrn (`doi:10.2139/ssrn.7716180`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract compares an equal-weight basket of tokenization-leading financial stocks with Bitcoin. This can be turned into a tradable dollar-neutral spread, long the basket and short a Bitcoin proxy, using only daily prices. The engine cannot mix crypto pairs with stocks, so GBTC stands in for Bitcoin.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
GBTC has Yahoo history from 2015, so it covers the warm-up. Weights are constant, so the first decision date simply sets the targets. If a ticker has missing data on a date, skip that rebalance.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tokenization-leaders-minus-btc-krause-2026 --match yes` (or `--match no --note "..."`)
