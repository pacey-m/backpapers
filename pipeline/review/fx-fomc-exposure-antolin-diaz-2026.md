# Currency Sorts on Exposure to U.S. Monetary Policy Surprises (`fx-fomc-exposure-antolin-diaz-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: U.S. Interest Rate Surprises and Currency Returns (Juan Antolín-Díaz, Gino Cenedese, Shangqi Han, Lucio Sarno, 2026). https://doi.org/10.1093/rfs/hhag109
- Found by: openalex (`doi:10.1093/rfs/hhag109`); text used: full text (https://www.repository.cam.ac.uk/bitstreams/3edd81e4-dade-456f-a95a-7649dbd4589e/download), read in memory, references and proofs removed (10,803 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The sorting signal needs monetary policy and central bank information shocks identified from 30-minute futures and spot data around FOMC announcements, plus macro characteristics (net foreign assets, trade centrality, inflation, GDP growth, 10-year yields). None of this is in our data, and any daily-price substitute would be a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.59, annual return: 0.0505, annual vol: 0.0862
- Where: Table 5, Panel B (out of sample, January 2009 to January 2023), equally weighted long-short 'Mix' column; gross of transaction costs.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-fomc-exposure-antolin-diaz-2026 --match yes` (or `--match no --note "..."`)
