# Cross-Sectional 12-1 Momentum Deciles in S&P 500 Stocks (Zero-Net) (`cs-momentum-sp500-decile-goyal-2017`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Cross-Sectional and Time-Series Tests of Return Predictability: What Is the Difference? (Amit Goyal, Narasimhan Jegadeesh, 2017). https://doi.org/10.1093/rfs/hhx131
- Found by: openalex (`doi:10.1093/rfs/hhx131#s-p-500-stock-cross-sectional-momentum`); text used: abstract only (no open full text)
- One of several strategies in this paper: S&P 500 stock cross-sectional momentum: Monthly, rank S&P 500 members by 12-1 month return, go long the top decile and short the bottom decile equal weight (zero-net), as the paper's individual-stock CS test.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The individual-stock cross-sectional momentum test can be built from S&P 500 point-in-time members' daily closes. It is distinct from the main multi-asset futures entry, so it is not a near-copy of it.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the trading-session index: t is the last row, t-21 is row -22 and t-252 is row -253 (counting from the end, 0-indexed). Only include stocks with non-NaN values at both points. Return an empty or zero-weight result if fewer than 20 stocks qualify.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review cs-momentum-sp500-decile-goyal-2017 --match yes` (or `--match no --note "..."`)
