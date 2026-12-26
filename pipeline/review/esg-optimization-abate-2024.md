# ESG-Constrained Mean-Variance and Downside-Risk Portfolios (`esg-optimization-abate-2024`)

- Outcome: **not_replicable** on 2026-12-26 (AI-generated, unverified)
- Paper: The integration of environmental, social and governance criteria in portfolio optimization: An empirical analysis (Guido Abate, Ignazio Giorgio Basile, Pierpaolo Ferrari, 2024). https://doi.org/10.1002/csr.2682
- Found by: openalex (`doi:10.1002/csr.2682`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/csr.2682)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy is a mean-variance (and downside-risk) optimisation constrained by environmental, social and governance ratings. Those ratings cannot be derived from free daily prices, and without them nothing of the paper's idea is left to test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review esg-optimization-abate-2024 --match yes` (or `--match no --note "..."`)
