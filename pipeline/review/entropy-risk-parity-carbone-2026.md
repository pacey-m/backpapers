# Entropy-Informed Risk Parity on Equity Indices (`entropy-risk-parity-carbone-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Entropy-informed risk parity and structural risk allocation (A. Carbone, Linda Ponta, Luigi Riso, Maria Grazia Zoia, 2026). https://doi.org/10.1016/j.irfa.2026.105551
- Found by: openalex (`doi:10.1016/j.irfa.2026.105551`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's risk-parity scheme with entropy-based risk budgets can be approximated with daily closes of ETF proxies, computing the cluster divergence on a daily volatility series instead of tick data. Only the abstract is available, so many details are our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Cap the history at 500 volatility values, which needs 504 returns. The warm-up from 2015 gives more than 252 values before 2018.

Use the same return dates for the covariance as for the volatility values.

In coordinate descent the update is x_i = (-s_i + sqrt(s_i^2 + 4*C_ii*b_i)) / (2*C_ii), where s_i = sum over j != i of C_ij*x_j.

Drop sessions with a missing price in any of the five ETFs before computing returns.

For the sign series, drop leading zeros before forward-filling.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review entropy-risk-parity-carbone-2026 --match yes` (or `--match no --note "..."`)
