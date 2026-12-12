# Pooled-OLS Stock Ranking on Price-Based Anomaly Characteristics (`ml-ols-price-factors-hao-2026`)

- Outcome: **published** on 2026-12-12 (AI-generated, unverified)
- Paper: Machine Learning and Stock Return Predictability: Out-of-Sample Evidence from China’s Growth Boards (瑗宇 郝, 2026). https://doi.org/10.70267/fer.v3n8.131150
- Found by: openalex (`doi:10.70267/fer.v3n8.131150`); text used: open-access PDF (https://journals.zeuspress.org/index.php/FER/article/download/2104/1874), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The core idea (rank stocks monthly with a model fitted on rolling windows of cross-sectionally ranked anomaly characteristics, then trade the top-minus-bottom quintile) can be tested on S&P 500 members using the price-only characteristics and the simplest model in the paper's ladder (OLS). Volume, accounting and industry inputs, Chinese growth-board stocks and the tree and neural-network models are not available, so this is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.56, annual return: 0.342, annual vol: 0.219
- Where: Table 6 (Economic Value Test), OLS row: equal-weighted Q5-Q1 long-short, monthly rebalance, 130 out-of-sample months Oct 2015-Jul 2026, gross of costs (net Sharpe 1.50, net annualized return 32.9% at 15 bps one-way).

## Notes from extraction to coding
Build the month-end list from the price index (last session of each calendar month); the current decision date is itself a month-end. Feature month-ends need 253 prior sessions, including the month-end itself. Labels need the next month-end close, so the most recent training month-end is the previous month-end. Characteristic computation: vectorise over stocks with numpy arrays. For IVOL, beta = cov(r_i, r_m)/var(r_m) over the 21 days; residual = r_i - alpha - beta*r_m; use std with ddof=1. Market return uses nanmean across columns each day. Ranks: pandas rank(method='average') per month across eligible stocks; if n==1, set 0. Replace inf/nan in raw characteristics with nan before ranking, then fill ranked nan with 0. Fit with np.linalg.lstsq on [1, X]. Quintiles: sort by forecast; bottom = first floor(n/5) stocks, top = last floor(n/5); break ties by ticker order for determinism. Exclude stocks without a valid close on the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ml-ols-price-factors-hao-2026 --match yes` (or `--match no --note "..."`)
