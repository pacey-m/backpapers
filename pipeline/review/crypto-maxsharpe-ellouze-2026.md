# Rolling Maximum-Sharpe Portfolio of Five Cryptocurrencies (`crypto-maxsharpe-ellouze-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Cryptocurrency Portfolio Optimization Under Volatility and Tail Risk (Nidhal Ziadi Ellouze, Nesrine Gafsi, 2026). https://doi.org/10.3390/risks14110256
- Found by: openalex (`doi:10.3390/risks14110256`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's allocation rules need only daily prices of five large coins, all available as Yahoo crypto pairs. Only the abstract is available, so the rolling maximum-Sharpe rule is implemented with standard assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.92, annual return: None, annual vol: None
- Where: Abstract: out-of-sample Sharpe of the maximum-Sharpe weights, net of transaction costs (equal weight: 1.15; in sample: 0.88 vs 0.76). The abstract does not say whether this is the static or rolling version, or give the rebalancing frequency or annualisation.

## Notes from extraction to coding
Use only closes up to the decision date and do not forward-fill over missing history (SOL-USD starts in 2020). Return all-zero weights until all five coins have 366 valid closes. Skip a subset whose covariance matrix is singular. Clip tiny negative weights (above -1e-10) to 0 and renormalise.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-maxsharpe-ellouze-2026 --match yes` (or `--match no --note "..."`)
