# Market Timing on Google Search Volume for the Word 'Stock' (`google-stock-search-timing-perlin-2016`)

- Outcome: **not_replicable** on 2026-12-20 (AI-generated, unverified)
- Paper: Can We Predict the Financial Markets Based on Google's Search Queries? (Marcelo Perlin, João F. Caldeira, André Alves Portela Santos, Martin Pontuschka, 2016). https://doi.org/10.1002/for.2446
- Found by: openalex (`doi:10.1002/for.2446`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The market-timing rule is driven by weekly Google search frequency of the word 'stock', which no Yahoo price series provides, even approximately. Using VIX or returns as a stand-in would test a different strategy.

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
      `python -m pipeline review google-stock-search-timing-perlin-2016 --match yes` (or `--match no --note "..."`)
