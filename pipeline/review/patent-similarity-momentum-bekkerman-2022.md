# Technology Peer Momentum from Patent Text Similarity (`patent-similarity-momentum-bekkerman-2022`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: The Effect of Innovation Similarity on Asset Prices: Evidence from Patents’ Big Data (Ron Bekkerman, Eliezer M. Fich, Natalya V. Khimich, 2022). https://doi.org/10.1093/rapstu/raac014
- Found by: openalex (`doi:10.1093/rapstu/raac014`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is the past-month return of a stock's technological peers, and the peers are defined by text similarity across 7.7 million patents. No free daily price series can supply or approximate that peer map.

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
      `python -m pipeline review patent-similarity-momentum-bekkerman-2022 --match yes` (or `--match no --note "..."`)
