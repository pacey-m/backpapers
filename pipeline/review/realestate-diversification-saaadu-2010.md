# Multi-Asset Mean-Variance Portfolio with Real Estate, Commodities and Gold (`realestate-diversification-saaadu-2010`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: On the Portfolio Properties of Real Estate in Good Times and Bad Times1 (Jarjisu Sa‐Aadu, James D. Shilling, Ashish Tiwari, 2010). https://doi.org/10.1111/j.1540-6229.2010.00276.x
- Found by: openalex (`doi:10.1111/j.1540-6229.2010.00276.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a short-sales-constrained portfolio that diversifies across asset classes, including real estate, commodities and precious metals, and this can be tested with liquid ETFs. It is an allocation scheme without a timing signal, and the consumption-growth conditioning is only used to evaluate it, so the test is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Solve the non-negative quadratic problem with deterministic coordinate descent: start at y = 0 and repeatedly set y_i = max(0, (mu_i - sum over j != i of S_ij*y_j) / S_ii) in the listed asset order. Stop when the largest change is below 1e-10 relative to max(1, max y), or after 10,000 sweeps. If sum(y) <= 0, return all zeros. To form month-end prices, group the history by calendar year-month and take the last row of each group; the current month's group ends on the decision date. Return a weight of 0 for SHY.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review realestate-diversification-saaadu-2010 --match yes` (or `--match no --note "..."`)
