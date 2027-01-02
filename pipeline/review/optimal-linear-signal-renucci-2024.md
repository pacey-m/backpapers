# Optimal Linear Signal on a Treasury ETF (`optimal-linear-signal-renucci-2024`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Optimal Linear Signal: An Unsupervised Machine Learning Framework to Optimize PnL with Linear Signals (Pierre Renucci, 2024). https://arxiv.org/abs/2401.05337
- Found by: arxiv (`arxiv:2401.05337`); text used: full text (https://arxiv.org/html/2401.05337), read in memory, references and proofs removed (1,785 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and tests a daily timing strategy on IEF, but it never says which exogenous variables make up the signal or how they are transformed. The training length, significance threshold and z-score window are not given either, so there is no rule to copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.55, annual return: None, annual vol: None
- Where: Section 3, quantitative metrics for the version with the sign-correction factor and significance regularisation on IEF (effective Sharpe on traded days only: 1.19). The same section also shows 1.25 (effective 2.1) for an earlier chart and 0.09 over a longer period without the corrections; the executive summary quotes 1.2 for 2000-2023. Gross of transaction costs.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review optimal-linear-signal-renucci-2024 --match yes` (or `--match no --note "..."`)
