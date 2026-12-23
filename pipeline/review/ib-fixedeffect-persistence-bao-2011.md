# Investment Bank M&A Announcement Return Persistence (`ib-fixedeffect-persistence-bao-2011`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Do Investment Banks Matter for M&A Returns? (Jack Bao, Alex Edmans, 2011). https://doi.org/10.1093/rfs/hhr014
- Found by: openalex (`doi:10.1093/rfs/hhr014`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy needs M&A deal announcements, the advisory investment bank on each deal, and the acquirer's announcement-window returns. None of this can be derived from daily price series.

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
      `python -m pipeline review ib-fixedeffect-persistence-bao-2011 --match yes` (or `--match no --note "..."`)
