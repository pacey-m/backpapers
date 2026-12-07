# Residual-Momentum Group Rotation with Regime and Volatility Overlays (`residual-mom-group-rotation-chan-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: QuantCortex: Auditing Financial ML Backtests with Evaluation Contracts and Executable Checks (Jimmy Chan, Kevin Lee, 2026). https://arxiv.org/abs/2611.39297
- Found by: arxiv (`arxiv:2611.39297#residual-momentum-group-rotation-with-regime-and-volatility-`); text used: arXiv HTML (https://arxiv.org/html/2611.39297)
- One of several strategies in this paper: Residual-momentum group rotation with regime and volatility overlays: Weekly rotation across QQQ, VGT, GLD, TLT, SPY, VIG in three groups. It keeps the top two groups by 126-session information ratio versus QQQ and weights assets within them by positive residual-momentum scores from a one-factor regression on QQQ (60% cap). Total exposure is scaled by a 3-state Gaussian-mixture regime on QQQ return and volatility, and by a 20%/realised-vol multiplier clipped to [0.3, 1].
- Model: claude-opus-5-5
- Decision: replicate. The weekly rotation needs only daily closes of six US ETFs. Group ranking, residual momentum, a Gaussian-mixture regime fit on QQQ prices and a volatility scaler can all be computed in numpy from the price window. The strategy is a multi-asset residual-momentum rotation with risk overlays, so it is distinct from the paper's sector and country momentum, reversal and boosting rules.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.032, annual return: 0.0253, annual vol: None
- Where: Appendix B.2, Table 6, 'Corrected score' row: returns after 13 bps costs over 2018-2025. The Sharpe is relative to the SHV cash ETF; annual_return is compound annual growth. The original uncorrected version (Table 4 / Table 6 'Original score') reports CAGR 2.05% and Sharpe -0.044.

## Notes from extraction to coding
Implement EM for the Gaussian mixture in numpy. Use log-sum-exp for the posteriors and add 1e-5 * I to each covariance after every M-step. If a component's weight collapses (fewer than 2 effective observations), stop iterating and keep the last valid parameters. If the EM fails entirely (singular matrix), set regime exposure to 1.0. The 20-session rolling volatility feature needs 20 prior returns, so the fitting sample starts where it is defined; require at least 60 feature rows to fit, otherwise regime exposure = 1.0. Residual-momentum indexing: with the daily-return array ending at the decision session t (index -1), the scoring window is returns[-147:-21] (126 values) and the estimation window is returns[-273:-147] (126 values). This needs 273 returns, i.e. 274 prices. Group IR uses the last 126 daily returns including session t. The QQQ score is set to 0 explicitly, so QQQ never receives weight from residual momentum. Return weights for all six tickers every week, zeros included.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review residual-mom-group-rotation-chan-2026 --match yes` (or `--match no --note "..."`)
