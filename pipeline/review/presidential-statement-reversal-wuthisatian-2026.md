# Post-Statement Reversal After Negative Presidential Communications (`presidential-statement-reversal-wuthisatian-2026`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Presidential Communication and Stock Market Reactions: Evidence of Abnormal Returns Following Post-Election Presidential Statements in the 2024 U.S. Election Cycle (Phuvadon Wuthisatian, 2026). https://doi.org/10.34257/gjmbrc257582
- Found by: openalex (`doi:10.34257/gjmbrc257582`); text used: abstract only (open-access PDF: HTTP 403 for https://globaljournals.org:/GJMBR_Volume26/presidential-communication-and-stock-market-reactions-evidenc-8bbf6fa884.pdf?v=1783926046460)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is the sentiment classification of 40 specific presidential statements, which needs news and text data. No free daily price series gives those event dates or their sign, and a price-shock proxy would test a different idea.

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
      `python -m pipeline review presidential-statement-reversal-wuthisatian-2026 --match yes` (or `--match no --note "..."`)
