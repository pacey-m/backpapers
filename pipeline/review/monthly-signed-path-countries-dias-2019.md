# Monthly Signed Path Dependence on Country Equity Indices (`monthly-signed-path-countries-dias-2019`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: A Non-parametric Test and Predictive Model for Signed Path Dependence (Fabio Silva Dias, Gareth William Peters, 2019). https://doi.org/10.1007/s10614-019-09934-7
- Found by: openalex (`doi:10.1007/s10614-019-09934-7#monthly-signed-path-dependence-on-country-equity-indices`); text used: full text (https://link.springer.com/content/pdf/10.1007/s10614-019-09934-7.pdf), read in memory, references and proofs removed (4,830 characters)
- One of several strategies in this paper: Monthly signed path dependence on country equity indices: The dynamic sign predictor (continuation or reversal, chosen by the significance test) applied monthly to 21 MSCI country equity total-return indices in US dollars, equally weighted, with a rolling window of about 110 months. Country ETFs with prices from 2015 cannot fill that window early enough for a three-year backtest.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors test this monthly rule, but it learns on a rolling window of about 110 months. With prices from 2015, the first signal would come around March 2024, leaving less than the three years of backtest the engine needs.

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
      `python -m pipeline review monthly-signed-path-countries-dias-2019 --match yes` (or `--match no --note "..."`)
