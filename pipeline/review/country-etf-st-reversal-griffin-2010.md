# Short-Term Reversal Across Country ETFs (Long-Short) (`country-etf-st-reversal-griffin-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Do Market Efficiency Measures Yield Correct Inferences? A Comparison of Developed and Emerging Markets (John M. Griffin, Patrick J. Kelly, Federico Nardari, 2010). https://doi.org/10.1093/rfs/hhq044
- Found by: openalex (`doi:10.1093/rfs/hhq044`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes short-term reversal and momentum strategies across 56 country markets. Both can be tested with daily prices of country ETFs, so I implemented a cross-sectional long-short country ETF reversal rule from the abstract alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly rebalance on the last session of the week. If fewer than 10 ETFs have a valid 5-day return, hold no positions. Trades execute at the next close as per the engine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review country-etf-st-reversal-griffin-2010 --match yes` (or `--match no --note "..."`)
