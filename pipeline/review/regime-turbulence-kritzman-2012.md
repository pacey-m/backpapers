# Markov-Switching Turbulence Regimes: Stocks or Treasuries (`regime-turbulence-kritzman-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Regime Shifts: Implications for Dynamic Strategies (corrected) (Mark P. Kritzman, Sébastien Page, David Turkington, 2012). https://doi.org/10.2469/faj.v68.n3.3
- Found by: openalex (`doi:10.2469/faj.v68.n3.3`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a Markov-switching forecast of regimes that drives a dynamic allocation, and the market-turbulence regime can be computed from daily ETF prices alone. The inflation and growth regimes need macro data and are left out.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Implement Baum-Welch with scaled forward-backward recursions in numpy. The filtered probability is the normalised forward variable at the last observation, computed with the final parameters. Use np.linalg.pinv or solve for the covariance inverse. Floor the weekly average turbulence at 1e-8 before the log. Drop sessions with any missing sector return. The model is refitted from the same initialisation on every decision date, so it is deterministic and holds no state. If a state gets near-zero total responsibility during EM, keep its previous mean and variance. Label the states by fitted mean after EM and take the transition probabilities accordingly.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review regime-turbulence-kritzman-2012 --match yes` (or `--match no --note "..."`)
