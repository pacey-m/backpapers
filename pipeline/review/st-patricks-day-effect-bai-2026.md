# St. Patrick's Day Sentiment Effect (`st-patricks-day-effect-bai-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Is There a ‘Luck of the Irish’ Sentiment Effect? (Min Bai, Yafeng Qin, Emma Spence, Zhanqin Guo, 2026). https://doi.org/10.1111/acfi.70313
- Found by: openalex (`doi:10.1111/acfi.70313`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/acfi.70313)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a calendar effect: positive returns on St. Patrick's Day (March 17) in the US and Australian markets. It can be tested with daily closes of liquid ETFs and individual stocks, with details filled in from standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Engine fills at next session's close. To earn the return of target session T (close T-1 to close T), the order must fill at close T-1, so the decision is taken on the session before T-1 (two sessions before T). Then flatten with a decision on the session before T, filling at close T. Implement it by computing T as the first session on or after March 17 of the year, then entry decision = session two before T, exit decision = session one before T. Return weights 0 on all other days. Use the date index to find T from the available history; guard for missing data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review st-patricks-day-effect-bai-2026 --match yes` (or `--match no --note "..."`)
