# One-Month Momentum in a Risk-Capped ETF Portfolio (`momentum-markowitz-wallberg-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Simple Portfolios that Deliver Consistent Decent Returns (Oskar Edén Wallberg, Alexander Karolin, 2026). https://arxiv.org/abs/2610.36491
- Found by: arxiv (`arxiv:2610.36491`); text used: arXiv HTML (https://arxiv.org/html/2610.36491), references and proofs removed (19,089 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's one signal-driven portfolio (one-month momentum fed into a long-only, risk-capped optimiser) needs only daily ETF closes. The only substantial substitution is for the two recently launched crypto ETFs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.78, annual return: 0.08, annual vol: 0.08
- Where: Tables 24 and 25, 'Momentum Universe' (1-month momentum, Markowitz), full backtest 2005-01-01 to 2025-01-01, with 5 bp spread and IBIT/ETHA extended with coin prices. The return is geometric and in excess of the federal funds rate, and the Sharpe ratio is that excess return divided by volatility.

## Notes from extraction to coding
Only numpy, pandas and math are available, so write a deterministic convex solver.

Formulation: w = w_pre + b - s with b, s >= 0. Bounds are b_i <= min(0.05, max(0.10 - w_pre_i, 0)) and s_i <= min(0.05, w_pre_i). The other constraints are sum(b + s) <= 0.20, sum(w) <= 1 and w' Sigma_annual w <= 0.0064. The objective is alpha'w - 0.0005 * sum(b + s).

Forced sales: for a holding above 10%, set a minimum s_i = min(w_pre_i - 0.10, 0.05). If these forced sales together exceed the 0.20 budget, scale them down.

Solvers: ADMM (splitting the second-order cone, the box and the L1 budget) works. So does bisection on a risk-penalty multiplier with accelerated projected gradient inside. Target a weight accuracy of about 1e-5.

If the minimum-variance point of the trade set still exceeds 8% volatility, return that point.

Previous weights: use the engine's current holdings if the interface exposes them. Otherwise keep the last target and drift it with the returns since that decision, with cash unchanged. Building from all cash takes about five months under the turnover limit, which is intended.

Numerics: floor D at 1e-6 during EM. If fewer than 11 funds are eligible, use the sample correlation C directly. Set any tiny negative weights to 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momentum-markowitz-wallberg-2026 --match yes` (or `--match no --note "..."`)
