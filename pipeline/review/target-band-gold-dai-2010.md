# Two-Year Wealth Target with a No-Trade Band on Gold Futures (`target-band-gold-dai-2010`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Continuous-Time Markowitz's Model with Transaction Costs (Min Dai, Zuo Quan Xu, Xun Yu Zhou, 2010). https://doi.org/10.1137/080742889
- Found by: openalex (`doi:10.1137/080742889#no-trade-band-target-investing-on-gold-futures`); text used: open-access PDF (https://arxiv.org/pdf/0906.0678), read in memory, references and proofs removed (7,320 characters)
- One of several strategies in this paper: No-trade band target investing on gold futures: The same two-year target and no-trade band rule with the risky asset replaced by gold futures (GC=F), with unused capital left in cash, checked daily. It applies the allocation to a market whose path is largely unrelated to equities.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's buy, sell and no-trade boundaries can be computed numerically from fixed parameters, and the target-wealth rule then needs only daily gold futures returns. It trades a different instrument from the equity version, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- The boundaries depend only on fixed parameters, so compute them once and cache them. The implicit matrix is constant, so invert or factor it once with numpy.
- In y = ln(-x), with u(tau, y) = v: u_tau + 0.5 s^2 u_yy - (a + s^2/2) u_y + (a + s^2) u - s^2 (u_y^2/u + 2 e^y u_y/u - 2 e^y) = 0. The obstacles are -e^y + 1 - mu and -e^y + 1 + lam. u is negative everywhere on the grid.
- The grid runs from y = ln(1.1) (sell region) to y = ln(40). The condition v_x = 1 at the far end means u_N = u_(N-1) - (e^(y_N) - e^(y_(N-1))).
- Sanity check: with these a, s, lam and mu, xb(0) should be about -1.78 (from the paper's numerical example), so the initial exposure is about 1.28 times the gap. xs should stay roughly between -1.4 and -1.2. K must be below 1.
- The last NYSE session of a year is the last weekday on or before 31 December. If the decision date is that day in an odd year, it is the start of a new cycle (n = 0), not the end of the old one.
- The path needs at most about 505 sessions of history. Recompute it from the cycle start on every call, so no state is stored.
- Use the back-adjusted GC=F daily returns, not price levels.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review target-band-gold-dai-2010 --match yes` (or `--match no --note "..."`)
