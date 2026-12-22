# Co-Search Habitat Cluster Return Prediction (`cosearch-habitat-leadlag-leung-2016`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Network Analysis of Search Dynamics: The Case of Stock Habitats (Alvin Chung Man Leung, Ashish Agarwal, Prabhudev Konana, Alok Kumar, 2016). https://doi.org/10.1287/mnsc.2016.2470
- Found by: openalex (`doi:10.1287/mnsc.2016.2470`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is clusters built from Yahoo! Finance co-search records (which stocks users search together), and no free daily price series can supply or approximate that. Return-correlation clusters would measure something different from search habitats.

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
      `python -m pipeline review cosearch-habitat-leadlag-leung-2016 --match yes` (or `--match no --note "..."`)
