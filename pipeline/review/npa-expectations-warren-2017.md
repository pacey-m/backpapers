# New Product Announcement Reaction Conditioned on Past Announcements and News Sentiment (`npa-expectations-warren-2017`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Interpreting the Stock Returns to New Product Announcements: How the past Shapes Investors’ Expectations of the Future (Nooshin L. Warren, Alina B. Sorescu, 2017). https://doi.org/10.1509/jmr.14.0119
- Found by: openalex (`doi:10.1509/jmr.14.0119`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an event study of new product announcements. Its signals are counts of past announcements by the firm and its competitors, and the sentiment of past news. These come from press-release and news text, which no free daily price series can supply, even approximately.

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
      `python -m pipeline review npa-expectations-warren-2017 --match yes` (or `--match no --note "..."`)
