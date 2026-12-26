# Volatility Timing with a Long-Memory, Time-Varying GARCH Forecast (`fitvgarch-voltiming-bennasr-2014`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Modelling the volatility of the Dow Jones Islamic Market World Index using a fractionally integrated time-varying GARCH (FITVGARCH) model (Adnen Ben Nasr, Ahdi Noomen Ajmi, Rangan Gupta, 2014). https://doi.org/10.1080/09603107.2014.920476
- Found by: openalex (`doi:10.1080/09603107.2014.920476`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is mainly a volatility model, but it judges that model partly by portfolio allocation, so a volatility-timing rule can be built from it using daily closes only. The allocation rule is not in the abstract, so it is our assumption.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use numpy only. Write a small deterministic Nelder-Mead. Optimise in unconstrained space: logistic transforms for d, beta, phi, c (rescaled to [0.15, 0.85]) and gamma (rescaled to [1, 100]), and exp for omega.

Starting values for step 1: d = 0.4, beta = 0.5, phi = 0.2, omega = 0.1 * sample variance. Use fixed iteration limits (about 500 for step 1 and 1200 for step 2) with tolerance 1e-6. Keep the best point found even if it has not converged.

Precompute the two lag sums for each d with np.convolve on the squared residuals, padded with 500 copies of the sample variance. Only the h recursion then needs a Python loop.

In the step-2 start, clip the transforms away from the bounds so they stay finite. If V is not finite or not positive, return no change. Each decision is estimated from scratch, with no state carried between calls.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fitvgarch-voltiming-bennasr-2014 --match yes` (or `--match no --note "..."`)
