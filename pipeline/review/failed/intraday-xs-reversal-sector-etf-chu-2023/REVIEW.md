# Cross-Sectional Reversal of First-Half-Hour Returns in Sector ETFs (`intraday-xs-reversal-sector-etf-chu-2023`)

- Outcome: **failed** on 2026-12-22 (AI-generated, unverified)
- Paper: Cross-sectional reversal of intraday returns and investor heterogeneity in an emerging market (Xiaojun Chu, Shuang Song, 2023). https://doi.org/10.1016/j.bir.2023.01.002
- Found by: openalex (`doi:10.1016/j.bir.2023.01.002`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a cross-sectional reversal of intraday returns, which can be tested approximately with intraday bars of US sector ETFs as a proxy for the China A-share universe.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
XLC and XLRE have short histories. Let the cross-section vary by date, using only ETFs with data, and require at least 8. If 9 ETFs are valid, still take 3 long and 3 short at weight 1/6. If XLC's late start would delay the backtest too much, the coder may drop it, keeping the other 10 ETFs.

## Validation
- Code attempts: 4 (passed on the first try: no)
- Attempt 1 failed: data_coverage: XLC: no intraday prices at 2017-12-29 15:00, inside the first decision's lookback; XLC: no trades on 116 session(s), first 2018-01-02
- Attempt 2 failed: universe_matches_instruments: Strategy.universe and meta.instruments differ: only in code [], only in meta.json ['XLC']
- Attempt 3 failed: data_coverage: XLC: no intraday prices at 2017-12-29 15:00, inside the first decision's lookback; XLC: no trades on 116 session(s), first 2018-01-02
- Attempt 4 failed: universe_matches_instruments: Strategy.universe and meta.instruments differ: only in code [], only in meta.json ['XLC']

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review intraday-xs-reversal-sector-etf-chu-2023 --match yes` (or `--match no --note "..."`)
