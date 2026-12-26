# Single Index Model Optimal Stock Portfolio with a Cut-off Rate (`single-index-portfolio-kanchana-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Risk-Return Analysis for Constructing an Optimal Portfolio of Indian Information Technology Stocks: An Application of Sharpe's Single Index Model (Kanchana G A, Manoj Kumara N V., 2026). https://doi.org/10.5281/zenodo.25598968
- Found by: openalex (`doi:10.5281/zenodo.25598968`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Sharpe's Single Index Model selection rule needs only stock and index returns plus a risk-free rate, so it can be run monthly on point-in-time S&P 500 members. The Indian IT stocks and the Nifty 50 are replaced, so this is a loose test of the method.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by taking the last row of each calendar month in the history; the decision date is the latest month-end. Do not forward-fill missing month-end prices: drop any stock with a NaN among the 13. Use ddof=1 consistently for covariance, market variance and residual variance. SPY is not part of the candidate set unless it is also an index member (it is not). Exclude ^IRX from the candidates. If ^IRX is NaN on the decision date, use its last non-NaN value; it can be slightly negative, which needs no special handling. If no stock satisfies ERB > C_i, or SPY has fewer than 13 month-ends, return all zero weights. C* can be negative only in degenerate cases, since all candidates have R > Rf.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review single-index-portfolio-kanchana-2026 --match yes` (or `--match no --note "..."`)
