# Price-Based Anomaly Composite Long-Short (Korean anomalies study, tested on S&P 500) (`price-anomaly-composite-quintile-han-2020`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Market anomalies in the Korean stock market (Minyeon Han, Dong-Hyun Lee, Hyoung‐Goo Kang, 2020). https://doi.org/10.1108/jdqs-03-2020-0004
- Found by: openalex (`doi:10.1108/jdqs-03-2020-0004`); text used: abstract only (open-access PDF: HTTP 403 for https://www.emerald.com/insight/content/doi/10.1108/JDQS-03-2020-0004/full/pdf?title=market-anomalies-in-the-korean-stock-market)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper replicates 148 anomalies in Korean stocks, mostly built from accounting data. The abstract names no single rule, so I implemented a long-short composite of the price-only anomalies (momentum, short-term reversal, 52-week-high nearness, low volatility) on point-in-time S&P 500 members, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only stocks with at least 253 sessions of history on the decision date. Quintile size = floor(n/5), at least 1 stock per side. Percentile ranks via pandas rank(pct=True). Return zero weights if fewer than 50 valid stocks.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review price-anomaly-composite-quintile-han-2020 --match yes` (or `--match no --note "..."`)
