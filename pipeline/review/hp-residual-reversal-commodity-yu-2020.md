# Commodity Futures HP-Filter Residual Reversal (`hp-residual-reversal-commodity-yu-2020`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Effects of commodity exchange-traded note introductions: Adjustment for seasonality (Jinyoung Yu, Doojin Ryu, 2020). https://doi.org/10.1016/j.bir.2020.04.001
- Found by: openalex (`doi:10.1016/j.bir.2020.04.001`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes no direct trading rule, but its idea of isolating an 'irrational' residual from a trend/seasonal/cyclical decomposition of commodity futures returns can be tested as a cross-sectional reversal on CME commodity futures.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Implement the HP filter with numpy by solving (I + lambda*D'D) tau = y, where D is the second-difference matrix. Compute month-end values from the daily cumulated log-return index. Use the last month-end observation of each calendar month in the window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hp-residual-reversal-commodity-yu-2020 --match yes` (or `--match no --note "..."`)
