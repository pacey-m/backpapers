# Greenness and Transparency Factor (European Stocks) (`greenness-transparency-factor-alessi-2021`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: What greenium matters in the stock market? The role of greenhouse gas emissions and environmental disclosures (Lucia Alessi, Elisa Ossola, Roberto Panzica, 2021). https://doi.org/10.1016/j.jfs.2021.100869
- Found by: openalex (`doi:10.1016/j.jfs.2021.100869`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1572308921000280/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is a greenness-and-transparency factor built from firms' greenhouse gas emissions and environmental disclosure scores, which are not available from free daily price data. A low-carbon ETF spread would only be a loose proxy and the library already has similar green-minus-brown entries.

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
      `python -m pipeline review greenness-transparency-factor-alessi-2021 --match yes` (or `--match no --note "..."`)
