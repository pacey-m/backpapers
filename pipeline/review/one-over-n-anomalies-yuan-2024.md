# Equal Weighting Combined with Price Anomalies (Market-Hedged) (`one-over-n-anomalies-yuan-2024`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Why Naive $ 1/N $ Diversification Is Not So Naive, and How to Beat It? (Ming Yuan, Guofu Zhou, 2024). https://doi.org/10.1017/s0022109023001175
- Found by: openalex (`doi:10.1017/s0022109023001175`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes beating 1/N by combining it with anomaly portfolios, which can be tested with price-only anomalies on S&P 500 members. Only the abstract is available, so the anomalies, mixing weights and market hedge are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
t is the decision date. Require no missing values over the 253 closes. Break ties in scores by ticker name so the result is deterministic. Exclude SPY from the stock ranking and from N. A stock can be long in one anomaly and short in another, so net these before applying the 0.5 scaling. If SPY is missing on a date, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review one-over-n-anomalies-yuan-2024 --match yes` (or `--match no --note "..."`)
