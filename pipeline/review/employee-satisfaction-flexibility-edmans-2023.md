# Best Companies to Work For Portfolios and Labor Market Flexibility (`employee-satisfaction-flexibility-edmans-2023`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: Employee Satisfaction, Labor Market Flexibility, and Stock Returns Around the World (Alex Edmans, Darcy Pu, Chendi Zhang, Lucius Li, 2023). https://doi.org/10.1287/mnsc.2023.4889
- Found by: openalex (`doi:10.1287/mnsc.2023.4889`); text used: full text (https://www.ecgi.global/sites/default/files/2026-10/fin-433-2014_employee_satisfaction_labor_market_flexibility_and_stock_ret.pdf), read in memory, references and proofs removed (13,789 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy picks stocks from each country's Great Place to Work Best Companies lists, year by year. Daily prices do not contain that membership, the paper does not publish the lists, and no price-based signal can stand in for it.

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
      `python -m pipeline review employee-satisfaction-flexibility-edmans-2023 --match yes` (or `--match no --note "..."`)
