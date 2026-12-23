# News-Based Long-Run Growth Concern Factor (`news-growth-concern-factor-liu-2022`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Long‐Run Risk: Is It There? (YUKUN LIU, Ben Matthies, 2022). https://doi.org/10.1111/jofi.13126
- Found by: openalex (`doi:10.1111/jofi.13126`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is a measure of investor concern about economic growth built from news coverage text, and no free daily price series can approximate it. It is also an asset-pricing factor study with no explicit trading rule.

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
      `python -m pipeline review news-growth-concern-factor-liu-2022 --match yes` (or `--match no --note "..."`)
