# CRRA-CVaR Long-Short Allocation across US, China and Gold (`vine-cvar-rl-gelissen-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Data-Driven Dynamic Portfolio Selection with Vine Copula Simulation and Reinforcement Learning (Gabriël M. J. Gelissen, Fengyi Yuan, 2026). https://arxiv.org/abs/2610.20037
- Found by: arxiv (`arxiv:2610.20037`); text used: arXiv HTML (https://arxiv.org/html/2610.20037), references and proofs removed (7,885 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper allocates monthly across US equity indices, Chinese equity ETFs and gold under a CRRA utility and CVaR objective, all computable from daily prices. The neural vine and reinforcement-learning policy cannot be trained in the engine, so we test a much simpler one-period optimiser with the same objective and portfolio limits.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.682, annual return: 0.2986, annual vol: 0.1645
- Where: Table 4, row 'NN-vine' (one-period optimiser on the neural-vine law, closest to our rules), 22 monthly periods between July 2024 and June 2026; annual return is CAGR. The headline reinforcement-learning ensemble (NN-vine-RL), which we do not replicate, reports Sharpe 2.309, CAGR 34.13% and volatility 13.22% in the same table.

## Notes from extraction to coding
Use only rows where all seven closes are present, then take the last 565. If an EWMA variance is zero, floor it at 1e-12. Return order is oldest first; the 484 blocks are rows k..k+20 for k = 0..483 of the 504-row z matrix. A move is feasible if both changed weights stay within [-0.20, 0.60] and the gross exposure stays at or below 1.5 (tolerance 1e-9); sum(w) = 1 is preserved automatically. Break ties by the first pair in the universe order (i = receiver, j = giver). If any scenario has X <= 0.01, treat the candidate as infeasible. The search starts from equal weights every month, not from the previous solution.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vine-cvar-rl-gelissen-2026 --match yes` (or `--match no --note "..."`)
