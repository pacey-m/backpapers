# Retail Order Imbalance Long-Short, Conditional on Retail Trading Intensity (`retail-order-imbalance-barber-2024`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Resolving a Paradox: Retail Trades Positively Predict Returns but Are Not Profitable (Brad M. Barber, Shengle Lin, Terrance Odean, 2024). https://doi.org/10.1017/s0022109023000601
- Found by: openalex (`doi:10.1017/s0022109023000601`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/6AAA9078F50C2597F44D73FA6A8E3F0D/S0022109023000601a.pdf/div-class-title-resolving-a-paradox-retail-trades-positively-predict-returns-but-are-not-profitable-div.pdf), read in memory, references and proofs removed (7,110 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is daily retail order imbalance and abnormal retail trade counts, identified from sub-penny prices in TAQ trade records, which free price data cannot provide or approximate. The paper's attention proxies only matter in combination with that imbalance, so a price-only version would not test its idea.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.066, annual vol: None
- Where: Introduction and Figure 1, Graph C: equal-weighted long top / short bottom imbalance quintile, stocks outside the top decile of abnormal retail volume. It is a 5-day market-adjusted return of 13.0 bps, annualised, before costs. The top-decile stocks give -14.8%.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review retail-order-imbalance-barber-2024 --match yes` (or `--match no --note "..."`)
