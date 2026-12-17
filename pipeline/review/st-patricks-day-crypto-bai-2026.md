# St. Patrick's Day Effect in Bitcoin and Ether (`st-patricks-day-crypto-bai-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Is There a ‘Luck of the Irish’ Sentiment Effect? (Min Bai, Yafeng Qin, Emma Spence, Zhanqin Guo, 2026). https://doi.org/10.1111/acfi.70313
- Found by: openalex (`doi:10.1111/acfi.70313#st-patrick-s-day-crypto`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/acfi.70313)
- One of several strategies in this paper: St. Patrick's Day crypto: Long BTC-USD and ETH-USD only for the March 17 UTC day, flat otherwise; daily rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's St. Patrick's Day calendar effect can be tested on crypto as a distinct spin-off. Long BTC-USD and ETH-USD for the March 17 UTC day is a simple calendar rule that daily crypto prices can express, and it is not a near-copy of the main equity-index entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision dates are session dates. On the date with month==3 and day==15 return {BTC-USD: 0.5, ETH-USD: 0.5}. On all other dates return 0 for both. March 15 fills at the March 16 close, and the March 16 zero target fills at the March 17 close, so the position earns exactly the March 17 close-to-close return. If the engine treats a missing decision as no change, return explicit zeros on every other date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review st-patricks-day-crypto-bai-2026 --match yes` (or `--match no --note "..."`)
