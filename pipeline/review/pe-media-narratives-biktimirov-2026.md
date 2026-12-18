# Media Narrative Polarity and Hype for Listed Private Equity (`pe-media-narratives-biktimirov-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Media narratives and listed private equity returns: evidence from topic modelling (Ernest N. Biktimirov, Mohammed H. I. Dore, 2026). https://doi.org/10.1080/13504851.2026.2774417
- Found by: openalex (`doi:10.1080/13504851.2026.2774417`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signals are topic-level sentiment and coverage-intensity measures built from 8,837 Wall Street Journal articles with topic modelling. No free daily price series can approximate them. Only the abstract was available.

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
      `python -m pipeline review pe-media-narratives-biktimirov-2026 --match yes` (or `--match no --note "..."`)
