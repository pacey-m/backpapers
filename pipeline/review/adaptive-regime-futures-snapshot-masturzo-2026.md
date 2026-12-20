# Adaptive Macro-Regime Equity Futures Allocation (Snapshot) (`adaptive-regime-futures-snapshot-masturzo-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Snapshots of Adaptive Macro Regimes for Dynamic Equity Allocation (Derived from original PMR research written by Jim Masturzo, Omid Shakernia, and Alex Pickard using AI and an editor, 2026). https://doi.org/10.3905/snp.2026.jpm.068
- Found by: openalex (`doi:10.3905/snp.2026.jpm.068`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes an adaptive macro-regime composite that reweights indicators by recent predictive efficacy to set equity exposure. I implemented it from the abstract only, using price-only macro proxies traded through equity-index futures, which differs from the SPY version already in the library.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
History is capped at about 700 sessions, which covers the 504-session efficacy window. Indicator 1 needs 252 sessions of history, so the first 252 sessions of each window use fewer indicator observations. Skip a past month-end for an indicator if its lookback is unavailable. Use ES returns from back-adjusted prices (ratios). HG/GC ratio uses the back-adjusted price ratio, and its 63-session change is the ratio's percent change. Realized volatility is the standard deviation of daily ES returns over 21 sessions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review adaptive-regime-futures-snapshot-masturzo-2026 --match yes` (or `--match no --note "..."`)
