# Inflation-Augmented P/E Tactical Allocation (South Africa) (`iape-tactical-allocation-saville-2011`)

- Outcome: **not_replicable** on 2026-12-20 (AI-generated, unverified)
- Paper: Using an inflation-augmented price-earnings ratio to guide tactical asset allocation (Adrian David Saville, 2011). https://doi.org/10.4102/sajems.v12i2.277
- Found by: openalex (`doi:10.4102/sajems.v12i2.277`); text used: open-access PDF (https://sajems.org/index.php/sajems/article/download/277/95), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the market's trailing price-earnings ratio plus CPI inflation (the IAPE metric), which needs index earnings and CPI series that Yahoo daily prices cannot provide. A price-only proxy would not be the paper's signal.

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
      `python -m pipeline review iape-tactical-allocation-saville-2011 --match yes` (or `--match no --note "..."`)
