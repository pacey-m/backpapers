# S&P 500 Hedged Against VIX Changes (Unspanned Equity Premium) (`vix-hedged-equity-hager-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: The Equity Premium across VIX States (Diego Hager, Martin Jehli, 2026). https://doi.org/10.2139/ssrn.7787599
- Found by: ssrn (`doi:10.2139/ssrn.7787599`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract has no explicit trading rule, but its main finding (most of the equity premium sits in the part of the S&P 500 return that VIX changes do not span) suggests a testable VIX-hedged equity strategy. Implemented from the abstract only, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
VIXY has about 36+ months of history before 2018 (since 2011). If fewer than 36 monthly returns are available, hold SPY only. If the regression is degenerate, VIXY weight is 0. Use only data up to and including the decision date.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 800 needs 46 more sessions before 2015-01-02; reduce lookback or move config.DATA_START earlier

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vix-hedged-equity-hager-2026 --match yes` (or `--match no --note "..."`)
