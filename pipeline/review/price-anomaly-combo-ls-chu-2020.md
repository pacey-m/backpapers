# Combined Price-Based Anomaly Long-Short on S&P 500 Stocks (`price-anomaly-combo-ls-chu-2020`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: The Causal Effect of Limits to Arbitrage on Asset Pricing Anomalies (Yongqiang Chu, David A. Hirshleifer, Liang Ma, 2020). https://doi.org/10.1111/jofi.12947
- Found by: openalex (`doi:10.1111/jofi.12947`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract does not give a single price-only rule, but the combined long-short anomaly portfolio can be approximated with price-based anomalies (momentum, short-term reversal, low volatility, 52-week high) on point-in-time S&P 500 members. Accounting-based anomalies are dropped.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only stocks with a full 253-session window. Percentile-rank each signal with pandas rank(pct=True). Weights: +0.5/n_long for longs, -0.5/n_short for shorts. If fewer than 50 valid stocks, hold no change.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review price-anomaly-combo-ls-chu-2020 --match yes` (or `--match no --note "..."`)
