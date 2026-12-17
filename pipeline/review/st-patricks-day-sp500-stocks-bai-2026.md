# St. Patrick's Day Single-Stock Basket (S&P 500 members) (`st-patricks-day-sp500-stocks-bai-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Is There a ‘Luck of the Irish’ Sentiment Effect? (Min Bai, Yafeng Qin, Emma Spence, Zhanqin Guo, 2026). https://doi.org/10.1111/acfi.70313
- Found by: openalex (`doi:10.1111/acfi.70313#st-patrick-s-day-single-stocks`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/acfi.70313)
- One of several strategies in this paper: St. Patrick's Day single stocks: Long an equal-weight basket of S&P 500 members (SP500 list) for the March 17 session only, flat otherwise; daily rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a positive St. Patrick's Day return effect in US stocks. It can be tested on S&P 500 members with daily closes, using a single-day long basket.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The rules text on timing is awkward. Implement: find the target session T = first NYSE session on or after March 17 of each year. On the session immediately before T (decision date), set equal weights across the current S&P 500 members. On T, set all weights to 0. Execution is at the next session's close, so the weights decided on the day before T fill at T's close, and weights set on T fill at the close of T+1. That would earn the T+1 return, not T's. To earn T's close-to-close return, you would need to decide two sessions before T (fill at the close before T) and flatten on the session before T (fill at T's close). Use that: decide long on T-2, flat on T-1, flat otherwise. All other days return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review st-patricks-day-sp500-stocks-bai-2026 --match yes` (or `--match no --note "..."`)
