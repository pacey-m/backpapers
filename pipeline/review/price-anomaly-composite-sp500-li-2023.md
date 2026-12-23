# Price-Based Anomaly Composite Long-Short (China A-share Anomaly Replication Proxy) (`price-anomaly-composite-sp500-li-2023`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Replicating and Digesting Anomalies in the Chinese A-Share Market (Zhibing Li, Laura Xiaolei Liu, Xiaoyu Liu, K.C. John Wei, 2023). https://doi.org/10.1287/mnsc.2023.4904
- Found by: openalex (`doi:10.1287/mnsc.2023.4904`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, and it gives no single trading rule. It reports that most of 469 anomalies fail under value-weighted mainboard tests, with price-based reversal and lottery or volatility effects among the survivors in China. We test a composite of three price-only anomalies on S&P 500 stocks as a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with NaN in any signal. Rebalance targets are zero for anything not in the top or bottom quintile. Use simple daily returns from adjusted closes. Standardise each signal across the eligible universe on the decision date before averaging.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review price-anomaly-composite-sp500-li-2023 --match yes` (or `--match no --note "..."`)
