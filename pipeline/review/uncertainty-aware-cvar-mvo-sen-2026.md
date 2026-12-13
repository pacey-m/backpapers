# Adaptive Uncertainty-Aware Multi-Asset Optimization (Mean-Variance-CVaR with Uncertainty Penalty) (`uncertainty-aware-cvar-mvo-sen-2026`)

- Outcome: **published** on 2026-12-13 (AI-generated, unverified)
- Paper: Adaptive Uncertainty Aware Portfolio Optimization (Jaydip Sen, Subhasis Dasgupta, 2026). https://doi.org/10.2139/ssrn.7740120
- Found by: ssrn (`doi:10.2139/ssrn.7740120`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract proposes a long-only portfolio optimizer that combines return forecasts, a penalty for forecast uncertainty, a market-state-dependent risk aversion, volatility and CVaR penalties, transaction costs and a deviation-based rebalancing rule. All of these can be built from daily ETF closes. Only the abstract is available and the chapter reports no results, so every specification detail below is our own assumption and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Lookbacks need 252 returns plus 252 sessions for the rolling volatility median, so about 525 sessions of history; return no change (or hold cash) until enough history exists. Projection onto the capped simplex {0<=w<=0.4, sum=1}: bisection on a shift tau with w = clip(v - tau, 0, 0.4), solving sum = 1 to 1e-10. Compute CVaR on the current iterate each step, selecting the worst 13 scenario days by sorting the portfolio returns (use a stable sort for determinism). On the first decision w_prev is all zeros: use the turnover penalty with w_prev = 0 and always trade. w_prev means the current actual holdings (the scaled weights, which may sum to less than 1), but the optimiser still optimises fully invested weights before vol scaling. If no ETF has a NaN this needs no special handling; otherwise drop ETFs with insufficient history and renormalise caps (the cap stays 0.40 unless fewer than 3 assets remain, then 1/n). Use the same 252-row return window for the covariance, the CVaR scenarios and m_252.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review uncertainty-aware-cvar-mvo-sen-2026 --match yes` (or `--match no --note "..."`)
