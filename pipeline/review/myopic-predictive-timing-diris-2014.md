# Myopic Predictive-Regression Timing of Stocks, Bonds and Bills (`myopic-predictive-timing-diris-2014`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Long-Term Strategic Asset Allocation: An Out-of-Sample Evaluation (Bart Franciscus Diris, Franz C. Palm, Peter C. Schotman, 2014). https://doi.org/10.1287/mnsc.2014.1924
- Found by: openalex (`doi:10.1287/mnsc.2014.1924`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes predictor-based single-period (myopic) market timing across stocks, bonds and bills, which can be approximated with a rolling predictive regression on price-derived predictors.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly closes: take the session closes at positions -1, -6, -11, ... from the window end. Skip the decision if the regression is degenerate (zero predictor variance) and return SHY 100%. Use np.linalg.solve with a small ridge (1e-8) for the covariance.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review myopic-predictive-timing-diris-2014 --match yes` (or `--match no --note "..."`)
