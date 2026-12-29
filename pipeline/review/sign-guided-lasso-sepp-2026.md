# Sign-Guided Lasso Factor Loadings for Multi-Asset ETF Allocation (`sign-guided-lasso-sepp-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: A Sign-Guided Lasso for Multi-Response Regression with Correlated Predictors (Artur Sepp, 2026). https://arxiv.org/abs/2612.42943
- Found by: arxiv (`arxiv:2612.42943`); text used: full text (https://arxiv.org/pdf/2612.42943), read in memory, references and proofs removed (8,484 characters), cut to the first 200,000 of 217,257 characters
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's portfolio backtest ranks ETFs by expected returns built from dated factor premiums supplied by an external capital market assumptions publication, on eleven factor series and a 247-ETF list that this paper does not define. The trailing-mean premium version is only a control and still needs the same undefined factors.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.658, annual return: 0.1097, annual vol: 0.1315
- Where: Online Appendix Table S5, HCGL baseline (private-equity loading admitted), Balanced mandate, gate On: fixed penalty, supplied premiums, own alpha, net of costs, cash-excess Sharpe, averaged over twelve annual calendars (January 2018 to September 2026).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sign-guided-lasso-sepp-2026 --match yes` (or `--match no --note "..."`)
