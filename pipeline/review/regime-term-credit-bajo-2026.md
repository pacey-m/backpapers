# Hidden-Markov Regime Rotation of Duration and Credit (`regime-term-credit-bajo-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Harvesting Term and Credit Risk Premia: A Regime-Based Fixed-Income Allocation Framework (Mario Bajo Traver, 2026). https://doi.org/10.3905/jfi.2026.029
- Found by: openalex (`doi:10.3905/jfi.2026.029`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a tradable regime-switching rule between bond durations and government versus corporate debt. US Treasury yield indices on Yahoo and bond ETFs allow an approximate test, with proxies for the shadow rate and the BBB spread.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Implement the EM for the Student-t HMM in numpy with a scaled forward-backward recursion. In the E-step, compute the latent weight u = (nu+1)/(nu + (x-mu)^2/sigma2) for each observation and state. In the M-step, mu = sum(g*u*x)/sum(g*u) and sigma2 = sum(g*u*(x-mu)^2)/sum(g), where g is the smoothed state probability. Update the transition matrix as usual and the initial probabilities from g at t=0. Include the t-density normalising constant using math.lgamma. The filtered probability is the normalised forward variable at the last observation, computed with the final parameters. Drop leading NaN rows. The yield tickers are signal-only and must have zero weight; their values are yields in percent, so do not take returns of them. ^IRX can be near zero or slightly negative, so do not take logs of it.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review regime-term-credit-bajo-2026 --match yes` (or `--match no --note "..."`)
