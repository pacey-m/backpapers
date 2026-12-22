# Price-Signal Composite Long-Short (proxy for ML Return Prediction) (`ml-price-signals-proxy-ls-gu-2020`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Empirical Asset Pricing via Machine Learning (Shihao Gu, Bryan Kelly, Dacheng Xiu, 2020). https://doi.org/10.1093/rfs/hhaa009
- Found by: openalex (`doi:10.1093/rfs/hhaa009`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/rfs/article-pdf/33/5/2223/33209812/hhaa009.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It names momentum, liquidity and volatility as the dominant signals, so I test a price-only long-short proxy on point-in-time S&P 500 members. The paper's actual ML models and its accounting characteristics are not reproduced.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Ranks use pandas rank(pct=True) on stocks with complete data over the lookback. Drop NaN stocks. If fewer than 50 stocks are eligible, return zero weights. Decile size is max(1, round(N/10)). Skip-month uses prices 21 sessions before t.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ml-price-signals-proxy-ls-gu-2020 --match yes` (or `--match no --note "..."`)
