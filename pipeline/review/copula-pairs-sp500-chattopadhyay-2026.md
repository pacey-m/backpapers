# Copula-Implied Pseudo-Cointegration Pairs Trading (`copula-pairs-sp500-chattopadhyay-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Beyond Linear Cointegration: A Copula-Implied Pseudo Cointegration Framework for Non-linear Pair Selection and Statistical Arbitrage (Subhajit Chattopadhyay, 2026). https://doi.org/10.2139/ssrn.7700618
- Found by: ssrn (`doi:10.2139/ssrn.7700618`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The core idea is copula-based pair selection, where a copula-implied residual is tested for stationarity, followed by threshold mean-reversion trading of the selected pairs. It needs only daily stock prices, so it can be approximated on the point-in-time S&P 500 universe. The Bayesian threshold calibration and the HMM regime-aware Markowitz overlay are replaced by fixed thresholds and equal pair weights.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Only numpy, pandas and math are allowed, so implement Phi with math.erf (vectorise with np.vectorize or an erf approximation). Implement Phi^{-1} with Acklam's rational approximation; inputs are always inside [1/253, 252/253]. Ranks for pseudo-observations: use average ranks for ties. Keep state across calls (formation parameters per pair: tickers, rho, sorted formation returns for the empirical CDFs, running CMI, position sign) and rebuild it on the last session of each month. If the strategy starts mid-month with no state, run a formation immediately on the first call and trade until the next month-end. If the engine supplies no persistent state, recompute the state deterministically from the history window: find the last month-end, redo the formation, and replay CMI and entries/exits over the sessions since then. Daily log returns in the trading period use consecutive closes; if a price is missing, close that pair. The Spearman matrix is the Pearson correlation of column-wise ranks; take the upper triangle, excluding the diagonal. Pairs with negative rho cannot rank in the top 200 by Spearman, so all rho values are positive in practice.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review copula-pairs-sp500-chattopadhyay-2026 --match yes` (or `--match no --note "..."`)
