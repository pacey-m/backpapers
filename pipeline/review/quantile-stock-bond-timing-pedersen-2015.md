# Quantile-Regression Stock and Bond Timing (`quantile-stock-bond-timing-pedersen-2015`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Predictable Return Distributions (Thomas Quistgaard Pedersen, 2015). https://doi.org/10.1002/for.2323
- Found by: openalex (`doi:10.1002/for.2323`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes forecasting stock and bond return distributions with quantile regression on state variables, which can be turned into a stock/bond timing rule using price-derived state variables and median (0.5-quantile) forecasts.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Implement LAD with numpy IRLS. If fewer than 60 usable samples exist, or the matrix is singular, hold zero weights (use lstsq with rcond=None for the OLS start and the IRLS solves). Compute forward returns only inside the available window, so there is no look-ahead. The current state must use data up to and including the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review quantile-stock-bond-timing-pedersen-2015 --match yes` (or `--match no --note "..."`)
