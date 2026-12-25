# Minimum Range-VaR Payoff Replication on a Multi-Asset Basket (`rvar-payoff-mi-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Dynamic portfolio selection under range value-at-risk with logarithmic returns (Hui Mi, Yuzhe Pan, Zuo Quan Xu, 2026). https://arxiv.org/abs/2610.26919
- Found by: arxiv (`arxiv:2610.26919`); text used: arXiv HTML (https://arxiv.org/html/2610.26919), references and proofs removed (15,657 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper gives an explicit replicating strategy for its optimal terminal wealth, and the exposure depends only on the price path, so daily ETF closes are enough. The market parameters and the multi-asset mix must be assumed by us.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The function can be stateless. The cycle start is the latest date in the history that is the last session of a calendar year before the current date's year. If today is itself the last session of its year (use the NYSE calendar, or the engine's equivalent, not future prices), today is a new start with n = 0, Z = 0 and a freshly estimated q. A simple test for this is that the next weekday that is not an NYSE holiday falls in a new year. Before the first cycle start (the last session of 2017), return zero weights, or let the cycle logic apply to whatever year-end is available if the engine only calls from 2018. About 505 sessions of history are enough.

Compute phi(d2)/Phi(d2) stably, using Phi(x) = 0.5*erfc(-x/sqrt(2)) with math.erfc. For d2 < -30, use the asymptotic ratio -d2 - 1/d2 to avoid 0/0. The gross cap then applies.

Sanity check: at n = 0, d2 = 1.244854 and h = 0.2057. With one asset of 15% volatility this gives a weight of 1.3717, which matches the paper's Table 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rvar-payoff-mi-2026 --match yes` (or `--match no --note "..."`)
