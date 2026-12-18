# Strict Intersection of Default App Indicators (multi-asset ETFs) (`strict-consensus-indicators-miao-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Accessibility-Driven Consensus in Trading Signals: A Strict Intersection Approach from Global Financial Apps (Xiang Miao, 2026). https://doi.org/10.32629/memf.v7i6.5722
- Found by: openalex (`doi:10.32629/memf.v7i6.5722`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes no single strategy, only a taxonomy of consensus indicators (the default free indicators of finance apps) combined by strict intersection. I implemented that idea as an all-indicators-agree long/short trend rule on liquid multi-asset ETFs, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute indicators from the adjusted closes in the window. Use EMAs with adjust=False and Wilder RSI via ewm(alpha=1/14, adjust=False). Return weight 0 for any ETF that lacks enough history (need about 60 sessions). Return explicit target weights each day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review strict-consensus-indicators-miao-2026 --match yes` (or `--match no --note "..."`)
