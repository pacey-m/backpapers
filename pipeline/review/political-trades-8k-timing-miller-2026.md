# Congressional Purchases Before Form 8-K Filings (`political-trades-8k-timing-miller-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Political transactions, company filings, and the STOCK act (Sophia Miller, Tyson Van Alfen, Guitao Wen, 2026). https://doi.org/10.1108/jfrc-02-2026-0105
- Found by: openalex (`doi:10.1108/jfrc-02-2026-0105`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy depends on disclosed congressional trade records and SEC 8-K/10-K/10-Q filing dates. No free daily price series can supply either, so a price-only test cannot reproduce it.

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
      `python -m pipeline review political-trades-8k-timing-miller-2026 --match yes` (or `--match no --note "..."`)
