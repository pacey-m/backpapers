# Party-in-Power Industry Rotation (Long-Short Sector ETFs) (`political-party-sector-ls-addoum-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Political Sentiment and Predictable Returns (Jawad M. Addoum, Alok Kumar, 2016). https://doi.org/10.1093/rfs/hhw066
- Found by: openalex (`doi:10.1093/rfs/hhw066`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a long-short industry rotation tied to which party holds power, which can be approximated with sector ETFs and a calendar of presidential terms. The tilt direction and industry assignments are our assumptions, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hardcode the party calendar by date. The weights only change on the first month-end after 2021-01-20 and after 2025-01-20. Rebalance monthly anyway to keep the weights at target.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review political-party-sector-ls-addoum-2016 --match yes` (or `--match no --note "..."`)
