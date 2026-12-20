# Quarterly Mean-Variance Allocation with Commodities and Trend-Based Moments (`commodity-moment-mv-alloc-gao-2018`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Do Commodities Add Economic Value in Asset Allocation? New Evidence from Time-Varying Moments (Xin Gao, Federico Nardari, 2018). https://doi.org/10.1017/s002210901700103x
- Found by: openalex (`doi:10.1017/s002210901700103x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a quarterly multi-asset allocation across stocks, bonds, cash and commodities using predicted moments, which can be approximated with ETF prices and a rolling mean-variance rule. The result is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
DBC starts in 2006 and GLD in 2004, so both are fine. Need 36 months of monthly history before 2018; use the available history up to ~700 sessions, and if fewer than 36 month-ends are available use at least 30. Month-end prices are the last session of each calendar month in the window. In non-quarter months return the current weights unchanged. For the first decision, wait for the first quarter-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review commodity-moment-mv-alloc-gao-2018 --match yes` (or `--match no --note "..."`)
