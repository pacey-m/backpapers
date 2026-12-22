# HEAVY-Style Volatility Timing on Treasury, Gold and Crude Futures (`heavy-vol-timing-futures-multi-shephard-2010`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Realising the future: forecasting with high‐frequency‐based volatility (HEAVY) models (Neil Shephard, Kevin Keith Sheppard, 2010). https://doi.org/10.1002/jae.1158
- Found by: openalex (`doi:10.1002/jae.1158#heavy-style-vol-timing-on-treasury-and-equity-index-futures`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/jae.1158)
- One of several strategies in this paper: HEAVY-style vol timing on Treasury and equity-index futures: Apply the same forecast-below-trailing-median rule, long when forecast variance is low and flat otherwise, to ZN=F, GC=F and CL=F separately with equal weights, rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes HEAVY volatility forecasting. A daily-return proxy for the realised measure lets a forecast-variance timing rule be tested on Treasury, gold and crude futures, which differ from the main entry's instruments.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Recompute the recursion from scratch on the available window at each decision. Require at least about 310 sessions of history (250 for L plus 60 for the median window) before trading; otherwise weight 0. Use returns, never price levels, because the futures are back-adjusted.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review heavy-vol-timing-futures-multi-shephard-2010 --match yes` (or `--match no --note "..."`)
