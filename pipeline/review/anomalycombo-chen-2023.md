# Combined Price Anomalies, Long-Short (Fama-MacBeth) (`anomalycombo-chen-2023`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Zeroing In on the Expected Returns of Anomalies (Andrew Y. Chen, Mihail Velikov, 2023). https://doi.org/10.1017/s0022109022000874
- Found by: openalex (`doi:10.1017/s0022109022000874`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/945133D5A3ECEEAF466AEE91551FD225/S0022109022000874a.pdf/div-class-title-zeroing-in-on-the-expected-returns-of-anomalies-div.pdf), read in memory, references and proofs removed (3,224 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's Fama-MacBeth anomaly-combination long-short strategy can be tested on S&P 500 stocks using the subset of predictors computable from prices. It is a loose proxy, since the paper combines 58 predictors, many of them accounting-based, and trains on 120 months.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Locate month-end sessions from the date index inside the last 500 rows; the current date t is itself a month-end. Offsets are in sessions (rows). A past month-end qualifies for a regression only if it has at least 253 rows up to and including it within the 500-row window. Require at least 50 eligible stocks in a cross-section, otherwise skip it. Solve with np.linalg.lstsq. Compute daily returns without forward-filling gaps. Top 20% means percentile rank of the forecast (rank/N, ascending) > 0.8, and top 40% means > 0.6; bottom 20% means <= 0.2, and bottom 40% means <= 0.4. Determine whether a name is held long or short from the sign of its current position. A held name that has left the index or is not eligible is closed. At the first decision there are no holdings, so only the 20% entry sets apply.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review anomalycombo-chen-2023 --match yes` (or `--match no --note "..."`)
