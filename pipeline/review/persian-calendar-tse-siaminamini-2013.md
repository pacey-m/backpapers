# Persian-Calendar Seasonality on the Tehran Stock Exchange (`persian-calendar-tse-siaminamini-2013`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: A Study to Examine Time-Varying Effectiveness of Stock Returns on Tehran Stock Exchange (Rahele SiamiNamini, Fereydoun RahnamaRoudposhti, Mohammad Hassan Janani, 2013). https://doi.org/10.5430/ijfr.v4n2p154
- Found by: openalex (`doi:10.5430/ijfr.v4n2p154`); text used: open-access PDF (https://www.sciedu.ca/journal/index.php/ijfr/article/download/2664/1519), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper documents calendar effects in the Tehran Stock Exchange index (TEDPIX). No Yahoo ticker or free daily series carries that index or any Iranian equity exposure, and the effects are tied to the Persian calendar and local market institutions, so a US or global proxy would not test the paper's claim.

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
      `python -m pipeline review persian-calendar-tse-siaminamini-2013 --match yes` (or `--match no --note "..."`)
