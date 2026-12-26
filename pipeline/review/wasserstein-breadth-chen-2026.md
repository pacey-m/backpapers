# Wasserstein-Penalised Mean-Variance Stocks versus Equal Weight (`wasserstein-breadth-chen-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Wasserstein Penalisation as an Endogenous Breadth Constraint in Penalised Mean-Variance Portfolio Selection (Jiahao Chen, 2026). https://arxiv.org/abs/2611.30046
- Found by: arxiv (`arxiv:2611.30046`); text used: arXiv HTML (https://arxiv.org/html/2611.30046), references and proofs removed (3,270 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's penalised Wasserstein mean-variance portfolio needs only daily closes (60-day means and a shrunk covariance), so it can be run on point-in-time S&P 500 members. We test its reported comparison against equal weighting as a long-short spread.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Solve with accelerated projected gradient (FISTA with a restart when the objective falls), using the Euclidean projection onto the simplex by sorting. Start from equal weights. Gradient: mu - 20*Sigma*phi - 0.001*phi/||phi||_2. Step = 1/L with L = 20*lambda_max(Sigma) + 0.001*sqrt(N). Get lambda_max(S) from the 60x60 matrix X X'/T. Never form products with the full N x N matrix in the loop: Sigma*phi = s*m*phi + (1-s)*X'(X phi)/T. Stop when the largest weight change is below 1e-9 or after 20000 iterations.

For the shrinkage term, sum_t ||x_t x_t' - S||_F^2 = sum_t (x_t'x_t)^2 - T*||S||_F^2, and ||S||_F^2 = ||X X'||_F^2 / T^2. d2 = ||S||_F^2 - N*m^2. If d2 <= 0, set s = 1.

Drop any column with a missing or non-positive close in the last 61 rows. If fewer than 50 stocks are eligible, return all zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review wasserstein-breadth-chen-2026 --match yes` (or `--match no --note "..."`)
