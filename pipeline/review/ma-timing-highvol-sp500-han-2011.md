# Moving-Average Timing of High-Volatility Stocks (hedged with SPY) (`ma-timing-highvol-sp500-han-2011`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: A New Anomaly: The Cross-Sectional Profitability of Technical Analysis (Yufeng Han, Ke Yang, Guofu Zhou, 2013). https://doi.org/10.1017/s0022109013000586
- Found by: openalex (`doi:10.1017/s0022109013000586`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it describes a moving-average timing rule applied to volatility-sorted stocks. That can be tested with daily S&P 500 member prices, so the details are filled in with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rank on returns computed from closes up to the decision date. Ignore stocks with fewer than 60 sessions of history. If no stock is above its MA, hold all cash, including no SPY.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-timing-highvol-sp500-han-2011 --match yes` (or `--match no --note "..."`)
