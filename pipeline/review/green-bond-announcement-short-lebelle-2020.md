# Short Issuers After Green Bond Announcements (`green-bond-announcement-short-lebelle-2020`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Corporate Green Bond Issuances: An International Evidence (Martin Lebelle, Souad Lajili Jarjir, Syrine Sassi, 2020). https://doi.org/10.3390/jrfm13020025
- Found by: openalex (`doi:10.3390/jrfm13020025`); text used: open-access PDF (https://www.mdpi.com/1911-8074/13/2/25/pdf?version=1583042837), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an event study of stock reactions to corporate green bond announcements. The only tradable idea it implies is shorting issuers briefly after an announcement, and that needs Bloomberg announcement dates, which no free price series provides.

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
      `python -m pipeline review green-bond-announcement-short-lebelle-2020 --match yes` (or `--match no --note "..."`)
