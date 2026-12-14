# Estimated Tangency Portfolio on Six Asset-Class ETFs (`est-tangency-six-asset-njoroge-2026`)

- Outcome: **published** on 2026-12-14 (AI-generated, unverified)
- Paper: Price of Ignorance (Paul Njoroge, 2026). https://doi.org/10.3905/jpm.2026.103
- Found by: openalex (`doi:10.3905/jpm.2026.103#estimated-tangency-portfolio`); text used: abstract only (no open full text)
- One of several strategies in this paper: Estimated tangency portfolio: Each month-end, estimate expected returns (for example the trailing 12-month mean of daily returns) and the covariance of the same six asset-class ETFs, then hold the long-only maximum-Sharpe (tangency) portfolio until the next month-end; this is the forecast-driven alternative the paper compares with risk parity.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The estimated-tangency alternative is a monthly long-only max-Sharpe optimisation on six asset-class ETFs, which daily prices can express. Details are filled in from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 252 daily returns up to the decision date. If the covariance is near-singular, the ridge handles it. Implement the optimiser with numpy only; the iterative active-set approach is: solve Sigma x = mu on the active set, drop any asset with x<=0, and repeat. If the active set becomes empty, return zero weights. Weights sum to 1 whenever any mean forecast is positive.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review est-tangency-six-asset-njoroge-2026 --match yes` (or `--match no --note "..."`)
