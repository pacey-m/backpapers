# Daily Sign Path Dependence across 21 Country Equity Indices (`daily-sign-dependence-countries-dias-2020`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: A Non-parametric Test and Predictive Model for Signed Path Dependence (Fabio Silva Dias, Gareth William Peters, 2020). https://doi.org/10.1007/s10614-019-09934-7
- Found by: openalex (`doi:10.1007/s10614-019-09934-7#daily-signed-path-dependence-on-country-equity-indices`); text used: full text (https://link.springer.com/content/pdf/10.1007/s10614-019-09934-7.pdf), read in memory, references and proofs removed (4,830 characters)
- One of several strategies in this paper: Daily signed path dependence on country equity indices: The paper's headline result: the same dynamic sign predictor applied daily to the 21 MSCI country equity indices, equally weighted, with a rolling window of about half the sample and a one-day forecast.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors state and test this trading rule, but its one-day effect is measured on the daily closes of 21 national markets, and US-listed country funds close in New York hours, so they cannot stand in for the foreign ones. The long rolling estimation window would also leave less than three years of backtest on our data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 3, DMA column (daily equity indices, gross of costs) gives a Sharpe ratio of 0.5516 on monthly returns, not annualised. The text only says the annualised value is close to two, so no annualised figure is recorded.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review daily-sign-dependence-countries-dias-2020 --match yes` (or `--match no --note "..."`)
