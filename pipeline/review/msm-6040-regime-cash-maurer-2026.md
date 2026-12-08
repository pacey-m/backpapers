# Markov-Switching Regime Filter on a 60/40 Portfolio (`msm-6040-regime-cash-maurer-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Mitigating Sequence-of-Returns Risk with Regime-Switching Asset Allocation: A Comparison of Econometric and Deep Learning Models in Portfolio Decumulation (Tom Maurer, Christian Müller-Kett, Thomas Zöller, 2026). https://doi.org/10.21203/rs.3.rs-11243482/v1
- Found by: openalex (`doi:10.21203/rs.3.rs-11243482/v1`); text used: open-access PDF (https://www.researchsquare.com/article/rs-11243482/latest.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The paper's best risk-adjusted strategy, a two-state Markov-switching filter on daily 60/40 returns that moves to cash when the bear probability crosses a threshold, needs only daily closes of an S&P 500 proxy and a long Treasury proxy. It can be estimated with numpy inside the engine's history window.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.78, annual return: 0.0459, annual vol: 0.0603
- Where: Table 5, row MSM: walk-forward out-of-sample Oct 2000 to Jul 2026, net of 10 bp per switch, cash at T-bill rate, Sharpe computed against a zero risk-free rate (threshold 0.175, Table A2).

## Notes from extraction to coding
Implement the Hamilton filter and Kim smoother (smoother needed only for the EM E-step) in log-space or with per-step normalisation to avoid underflow. M-step: mu_k and sigma_k^2 are weighted means and variances using the smoothed state probabilities; P_ij = sum of joint smoothed probabilities xi_t(i,j) divided by the sum of gamma_{t-1}(i); initial probabilities = gamma_1. The final signal must use the filtered probability on the last day, not the smoothed one. Identify the bear state after estimation as argmax(sigma^2). If EM fails numerically (NaN), keep the previous day's target weights, or 60/40 on the first decision. The paper's weekend/holiday handling is irrelevant here: use the engine's NYSE sessions. Daily re-estimation over ~2,000 decision dates with 700 observations is cheap enough in numpy; vectorise the forward-backward over states.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review msm-6040-regime-cash-maurer-2026 --match yes` (or `--match no --note "..."`)
