# Operating Cash-Flow Factor in Indian Stocks (`cashflow-factor-india-khatri-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: Asset Pricing Model: Empirical Investigation of the Indian Stock Market (U. Khatri, Nikunj Patel, 2026). https://doi.org/10.26794/258756712026306249-260
- Found by: openalex (`doi:10.26794/258756712026306249-260`); text used: abstract only (open-access PDF: GET https://financetp.fa.ru/jour/article/download/4827/2001 failed: <urlopen error timed out>)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper builds a four-factor model whose new factor is a long-short operating cash-flow portfolio of Indian (BSE) stocks, alongside size and book-to-market sorts. Every signal except the market factor needs accounting data and Indian single-stock data, which the engine does not have.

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
      `python -m pipeline review cashflow-factor-india-khatri-2026 --match yes` (or `--match no --note "..."`)
