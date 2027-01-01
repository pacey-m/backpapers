# Accruals Quality Premium in Four Stock Markets (`accruals-quality-seasonality-zhang-2018`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: Accruals Quality, Stock Return Seasonality, and the Cost of Equity Capital: International Evidence (Lijuan Zhang, Mark D. Wilson, 2018). https://doi.org/10.1111/1911-3846.12407
- Found by: openalex (`doi:10.1111/1911-3846.12407`); text used: full text (https://openresearch-repository.anu.edu.au/bitstreams/ab53077e-9e4d-4292-aeec-591340044ea8/download), read in memory, references and proofs removed (10,433 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's portfolio is long poor-accruals-quality stocks and short good-accruals-quality stocks, sorted on a score built from years of firm accounting data, which prices alone cannot produce. Three of its four markets (Japan, the United Kingdom, Australia) are also foreign stocks that we do not have.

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
      `python -m pipeline review accruals-quality-seasonality-zhang-2018 --match yes` (or `--match no --note "..."`)
