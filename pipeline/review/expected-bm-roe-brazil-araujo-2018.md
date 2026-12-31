# Book-to-Market and Forecast ROE Predictors of Brazilian Stock Returns (`expected-bm-roe-brazil-araujo-2018`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: Book-to-Market Ratio, return on equity and Brazilian Stock Returns (Rebeca Cordeiro da Cunha Araújo, Márcio André Veras Machado, 2018). https://doi.org/10.1108/rausp-04-2018-001
- Found by: openalex (`doi:10.1108/rausp-04-2018-001`); text used: full text (https://zenodo.org/records/1411593/files/RAUSP-04-2018-001.pdf), read in memory, references and proofs removed (8,048 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The predictors are built from company book value and net profit for a sample of Brazilian stocks, and our data holds only prices, with neither accounting figures nor a Brazilian stock universe. The paper's results are explanatory panel regressions, and it forms no portfolios.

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
      `python -m pipeline review expected-bm-roe-brazil-araujo-2018 --match yes` (or `--match no --note "..."`)
