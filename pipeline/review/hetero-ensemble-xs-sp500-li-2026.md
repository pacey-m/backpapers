# Heterogeneous Linear/Nonlinear Ensemble Cross-Sectional Stock Ranking (S&P 500 proxy) (`hetero-ensemble-xs-sp500-li-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: Diversification Across Predictors: Heterogeneous Ensemble Learning for Cross-Sectional Return Prediction (Danning Li, 2026). https://arxiv.org/abs/2611.12389
- Found by: arxiv (`arxiv:2611.12389`); text used: arXiv HTML (https://arxiv.org/html/2611.12389)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's idea (an ensemble of linear and nonlinear predictors scoring stocks cross-sectionally, then trading the top-ranked names) can be approximated with price-only features on the point-in-time S&P 500 universe. The Alpha158 volume factors are missing and the CSI300 market is different, so this is a loose proxy with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.846, annual return: 0.3856, annual vol: None
- Where: Table 3, DEE row: long-only top-50 equal-weight portfolio on CSI300, daily rebalancing, 2017-2020 test period, mean over 10 runs. This is not the long-short version used here.

## Notes from extraction to coding
Use numpy only, with np.random.default_rng(seed=fixed) per decision date so results are deterministic. Keep computation light: subsample training dates every 5 sessions, and standardise features by cross-sectional ranks. If the training set is too small (fewer than about 20 dates or 2000 rows) return no change or flat. Drop stocks with NaNs. MLP: tanh hidden layer, MSE loss, learning rate about 0.05, full batch. For lasso/elastic net use ISTA with about 100 iterations. If fewer than 100 stocks are scored, hold the previous weights. The sum of absolute weights is 1.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hetero-ensemble-xs-sp500-li-2026 --match yes` (or `--match no --note "..."`)
