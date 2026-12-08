# Persistent Subspace Momentum with Geometric-Mean Transport (Sector ETFs) (`geomean-transport-sector-mom-rodriguez-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: A Second Order Transport Scheme for Dynamic Portfolio Subspaces under a Varying Risk Metric (Alejandro Rodriguez Dominguez, 2026). https://arxiv.org/abs/2611.20911
- Found by: arxiv (`arxiv:2611.20911`); text used: arXiv HTML (https://arxiv.org/html/2611.20911)
- Model: claude-opus-5-5
- Decision: replicate. The paper is mostly numerical analysis, but its empirical section fully specifies a tradable rule computable from daily prices: cross-sectional momentum projected onto a risk-orthonormal principal-component subspace, with a 5% active-risk target and partial persistence, where the previous target is carried forward by geometric-mean transport. It can be proxied with the nine original Select Sector SPDR ETFs in place of the 48 Fama-French industries.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 4 reports only certainty equivalents (48 industries, geometric-mean transport: CE 8.364% after 10 bp costs, annualized turnover 1.557); no Sharpe ratio is given.

## Notes from extraction to coding
Keep c_prev, U_prev and Q_prev as instance attributes between calls (the calls are sequential). If the engine cannot persist state, rebuild the chain inside the call by running the update at each earlier month-end that has 504 sessions of history within the window, starting from c = c_new at the earliest one. Use numpy.linalg.eigh for every symmetric square root and inverse square root, clipping eigenvalues at 1e-12. Ledoit-Wolf intensity on demeaned returns X (T x n): S = X'X/T, m = trace(S)/n, d2 = ||S - mI||_F^2, b2 = min(d2, (1/T^2) * sum_t ||x_t x_t' - S||_F^2), delta = b2/d2, Q = (b2/d2)*m*I + (1 - b2/d2)*S; if d2 = 0, use S. MAD is the median of |s - median(s)|; if MAD = 0, skip clipping. Bisection for lambda: 50 iterations. Require 504 returns, i.e. 505 prices; return no position, or equal weight, until then.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review geomean-transport-sector-mom-rodriguez-2026 --match yes` (or `--match no --note "..."`)
