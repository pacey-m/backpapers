# Expected Book-to-Market and ROE Return Predictors in Brazilian Stocks (`expected-bm-roe-brazil-araujo-2018`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Book-to-Market Ratio, return on equity and Brazilian Stock Returns (Rebeca Cordeiro da Cunha Araújo, Márcio André Veras Machado, 2018). https://doi.org/10.1108/rausp-04-2018-001
- Found by: openalex (`doi:10.1108/rausp-04-2018-001`); text used: abstract only (open-access PDF: HTTP 403 for https://www.emerald.com/insight/content/doi/10.1108/RAUSP-04-2018-001/full/pdf?title=book-to-market-ratio-return-on-equity-and-brazilian-stock-returns)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is the expected future book-to-market ratio and ROE of Brazilian listed companies, built from accounting statements. No free daily price series can approximate that, and there are no usable Brazilian small-cap or value ETFs on Yahoo.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review expected-bm-roe-brazil-araujo-2018 --match yes` (or `--match no --note "..."`)
