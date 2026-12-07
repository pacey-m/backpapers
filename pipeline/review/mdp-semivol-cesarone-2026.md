# Most-Diversified Portfolio under Downside Semideviation (S&P 500) (`mdp-semivol-cesarone-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Semivariance and Semivolatility in Portfolio Selection: A Unified Framework for Downside-Risk Portfolio Models (Francesco Cesarone, Massimiliano Corradini, Nicolò Giunta, 2026). https://arxiv.org/abs/2611.32638
- Found by: arxiv (`arxiv:2611.32638`); text used: arXiv HTML (https://arxiv.org/html/2611.32638)
- Model: claude-opus-5-5
- Decision: replicate. The paper's best strategy on its Dow Jones sample, the most-diversified portfolio under below-zero semideviation (MDP-SVol0), needs only daily stock returns. It can be rebuilt on point-in-time S&P 500 members with a numpy optimizer, using a 500-session window and monthly rebalancing.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.089, annual return: 0.1606, annual vol: 0.1474
- Where: Table 4 (DowJones dataset), row MDP-SVol0: out-of-sample net of 50 bp costs, 504-day window, 21-day holding, long-only, no weight cap. Nasdaq-100 figures for the same model (Table 5): Sharpe 1.004, return 16.58%, vol 16.51%.

## Notes from extraction to coding
Precompute R (T x n) once per rebalance. Each iteration then needs only R @ y and R.T @ neg, which is cheap for n around 500.

Step size: start from a step of about 1/n relative to the gradient scale, or use Armijo backtracking (halve the step until f decreases). Keep the last accepted step as the next initial step times 2.

Simplex projection: sort z descending, find rho_idx = max{j : u_j - (cumsum_j - 1)/j > 0}, theta = (cumsum_{rho_idx} - 1)/rho_idx, z = max(z - theta, 0).

The objective is invariant to positive scaling, so the 1/T divisor does not matter.

On the first decision, or whenever fewer than about 501 sessions of history exist, return no position (or equal weight if the engine requires output) until a full window is available.

NaN handling: drop a column if any of its 501 closes is NaN.

The optimization is deterministic given the fixed starting point.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mdp-semivol-cesarone-2026 --match yes` (or `--match no --note "..."`)
