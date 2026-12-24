# Bitcoin 30-Day Return Forecast Timing with Rolling Regularised Regression (`btc-ml-30d-forecast-timing-liew-2018`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Crypto-Currency Investing Examined (Jim Kyung-Soo Liew, Richard Li, Tamás Budavári, Avinash Sharma, 2018). https://doi.org/10.31585/jbba-2-2-(2)2019
- Found by: openalex (`doi:10.31585/jbba-2-2-(2)2019`); text used: open-access PDF (https://jbba.scholasticahq.com/article/8720.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mainly an ML price-prediction study with no explicit trading rule. A tradable idea can still be derived from it: a rolling regression on its own price-based features (past returns, MA ratios, volatility) that predicts Bitcoin's 30-day return, going long only when the forecast is positive. Confidence is low because this is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight must be exactly 0 or 1. Drop rows with NaN features. Solve ridge via np.linalg.solve on (X'X + lambda*I) with the intercept left unpenalised. Training rows are those with s <= t-30. If the window has fewer than 100 rows, return 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-ml-30d-forecast-timing-liew-2018 --match yes` (or `--match no --note "..."`)
