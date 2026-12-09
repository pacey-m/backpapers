# Anomaly-Signal Disagreement Long-Short (Price-Based Proxy) (`anomaly-disagreement-hml-khmarskyi-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: 3D Portfolio Optimization: Jointly Optimizing Return, Risk, and Disagreement (Valentyn Khmarskyi, 2026). https://doi.org/10.2139/ssrn.7687901
- Found by: ssrn (`doi:10.2139/ssrn.7687901`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a tradable high-minus-low sort on a disagreement measure: the dispersion of directional signals from many anomaly characteristics. That can be approximated with price-only anomalies (momentum, reversal, volatility, beta, MAX, 52-week high) on point-in-time S&P 500 members. The accounting-based anomalies cannot be rebuilt, so this is a loose, low-confidence proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rebalance at each month-end. Require 253 closes (252 returns) per stock, and require SPY to have the same dates for the beta and IVOL regressions. Drop stocks with any missing value among the seven characteristics before ranking. Compute percentile ranks after that filter, as rank(method='average') / count. Quintiles: sort by D; the top quintile is the stocks with D >= the 80th percentile and the bottom quintile those with D <= the 20th percentile (pandas quantile, default linear interpolation). If fewer than 50 eligible stocks remain, return all-zero weights. SPY must always appear with weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review anomaly-disagreement-hml-khmarskyi-2026 --match yes` (or `--match no --note "..."`)
