# Robust Mean-Variance Futures Spread (Wasserstein Penalty vs Equal Weight) (`wasserstein-mv-futures-chen-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Wasserstein Penalisation as an Endogenous Breadth Constraint in Penalised Mean-Variance Portfolio Selection (Jiahao Chen, 2026). https://arxiv.org/abs/2611.30046
- Found by: arxiv (`arxiv:2611.30046#robust-mean-variance-across-futures-markets`); text used: arXiv HTML (https://arxiv.org/html/2611.30046), references and proofs removed (3,270 characters)
- One of several strategies in this paper: Robust mean-variance across futures markets: The same penalised Wasserstein mean-variance optimiser (60-day means, Ledoit-Wolf covariance, weekly) applied to a cross-asset futures set (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F, 6A=F), long the robust weights and short equal weights in the same markets.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The penalised robust mean-variance rule needs only daily returns, so it can be tested on CME futures. It applies the optimiser to a cross-asset universe and is traded as a spread against equal weights, so its returns should differ from the stock-based main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Solve with numpy only, using projected gradient ascent (FISTA with restart when the objective falls is fine) on the simplex, with the standard sort-based Euclidean projection. Start from equal weights. The gradient is mu - 2*10*Sigma@phi - 0.001*phi/norm(phi); the norm is at least 1/sqrt(N) on the simplex, so the objective is smooth there. A safe step is 1/L with L = 20*lambda_max(Sigma) + 0.001*sqrt(N). Iterate up to 20000 times and stop when the largest weight change is below 1e-10. Solve each date from scratch so results are deterministic. Compute returns from the forward-filled window without any further implicit filling. Return weights for every universe ticker on each weekly date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review wasserstein-mv-futures-chen-2026 --match yes` (or `--match no --note "..."`)
