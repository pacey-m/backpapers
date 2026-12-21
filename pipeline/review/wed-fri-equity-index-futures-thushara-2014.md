# Wednesday-to-Friday Long in US Equity Index Futures (`wed-fri-equity-index-futures-thushara-2014`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Day of the Week Effect of Stock Returns: Empirical Evidence from Colombo Stock Exchange (S.C. Thushara, Prabath Perera, 2014). https://doi.org/10.4038/kjm.v1i2.6451
- Found by: openalex (`doi:10.4038/kjm.v1i2.6451#wed-fri-equity-index-futures`); text used: open-access PDF (https://storage.googleapis.com/jnl-sljo-j-kjm-files/journals/1/articles/6451/submission/proof/6451-1-22901-2-10-20140204.pdf), read in memory
- One of several strategies in this paper: Wed-Fri equity index futures: Same weekday rule applied to ES=F, NQ=F, YM=F and RTY=F equally weighted: long from Tuesday close to Friday close, flat otherwise, rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The weekday rule (hold long Wednesday through Friday, flat otherwise) can be tested directly on CME equity index futures with daily prices. It uses a different instrument class from the main ETF-based entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decide purely from the weekday of the decision date: Mon/Tue/Wed -> 0.25 each long; Thu/Fri -> 0. Fills occur at the next close, so the realised position is long from Tuesday close to Friday close. Trading costs apply on entry and exit weekly.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review wed-fri-equity-index-futures-thushara-2014 --match yes` (or `--match no --note "..."`)
