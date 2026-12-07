# Macro-Anchored Short-Rate Model Term-Premium Timing of 10-Year Treasuries (`hw-anchor-term-premium-lauriola-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: The Macro Anchor as a Short-Rate Central Tendency: Bond Risk Premia and an Empirical-Design Decomposition (Saverio Lauriola, 2026). https://doi.org/10.2139/ssrn.7684104
- Found by: ssrn (`doi:10.2139/ssrn.7684104`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. Only the abstract is available, and the paper's macro anchor (neutral real rate plus trend inflation) is not on Yahoo. The core mechanism can still be approximated from Yahoo Treasury yield series: the observed 10-year yield minus the pure-expectations 10-year yield of a mean-reverting short-rate model whose central tendency is a trailing average of the short rate. That signal can time a 7-10 year Treasury ETF, so this is a low-confidence replication.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The anchor for each of the last 252 sessions needs its own trailing 252-session window, so 504 sessions of history are required. Return no position (all zeros) until that much ^IRX/^TNX history exists. Compute the anchor as a rolling 252-session mean of ^IRX/100, then s as a vectorised series, then compare the last value of s with the mean of its last 252 values. ^IRX can be 0 or slightly negative in 2015-2016; use the values as they are. Align the yield series to IEF's trading dates and forward-fill gaps of up to 5 sessions. If the signal is NaN at a decision date, keep weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hw-anchor-term-premium-lauriola-2026 --match yes` (or `--match no --note "..."`)
