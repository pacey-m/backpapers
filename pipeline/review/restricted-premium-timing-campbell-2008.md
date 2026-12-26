# Equity Premium Timing with Sign-Restricted T-Bill Regressions (`restricted-premium-timing-campbell-2008`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Predicting Excess Stock Returns Out of Sample: Can Anything Beat the Historical Average? (John Y. Campbell, Samuel Brodsky Thompson, 2008). https://doi.org/10.1093/rfs/hhm055
- Found by: openalex (`doi:10.1093/rfs/hhm055`); text used: open-access PDF (https://dash.harvard.edu/bitstreams/7312037c-4c39-6bd4-e053-0100007fdf3b/download), read in memory, references and proofs removed (6,850 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's method, a predictive regression with sign restrictions driving a mean-variance allocation to stocks, can be tested with the Treasury bill rate as predictor using SPY and the Yahoo index ^IRX. The regression must be estimated on a much shorter window than the paper's, so the test is a loose one.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The universe is SPY and ^IRX, and ^IRX must always have weight 0. Forward-fill ^IRX before taking month-end values. ^IRX is quoted in percent, can be near zero or slightly negative, and must not be filtered out for that. Drop pairs with a NaN in either series. Treat the predictor as having no variation if its variance is below 1e-12. The first month-end in the window may come from a partial month; use it as it is. Return a new target weight every month, including 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review restricted-premium-timing-campbell-2008 --match yes` (or `--match no --note "..."`)
