# Value/Glamour Strategy Conditioned on Fundamental Strength (`value-glamour-expectation-errors-piotroski-2012`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Identifying Expectation Errors in Value/Glamour Strategies: A Fundamental Analysis Approach (Joseph D. Piotroski, Eric C. So, 2012). https://doi.org/10.1093/rfs/hhs061
- Found by: openalex (`doi:10.1093/rfs/hhs061`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal compares a firm's book-to-market ratio with a fundamental-strength score built from financial statements (a Piotroski-style F-score variant). Accounting data is not available from free daily price series, and no price-only proxy would test the same mispricing idea.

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
      `python -m pipeline review value-glamour-expectation-errors-piotroski-2012 --match yes` (or `--match no --note "..."`)
