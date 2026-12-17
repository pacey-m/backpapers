# Green-Tilted Minus Conventional Crypto Basket Spread (`green-minus-conventional-crypto-brik-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Are carbon-footprint differentials priced in cryptocurrency returns? Evidence from green-tilted and conventional baskets (Hatem Brik, Amira Feidi, 2026). https://doi.org/10.1108/mf-03-2026-0206
- Found by: openalex (`doi:10.1108/mf-03-2026-0206`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's own test is a local-projection event study driven by daily carbon-footprint indicators, which free price data cannot supply. Its tradable content is a cross-sectional green-versus-conventional crypto spread, so I test that static long-short as a loose proxy, implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly decisions use the crypto calendar, with the week ending Sunday. All coins have history from 2017-11-09, so there is no warm-up. Renormalise the weights if a coin has a missing price.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review green-minus-conventional-crypto-brik-2026 --match yes` (or `--match no --note "..."`)
