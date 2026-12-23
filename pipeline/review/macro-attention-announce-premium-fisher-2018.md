# Macroeconomic Attention Index and Announcement Risk Premia (`macro-attention-announce-premium-fisher-2018`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Macroeconomic Attention and Announcement Risk Premia (Adlai J. Fisher, Charles Martineau, Jinfei Sheng, 2018). https://doi.org/10.1093/rfs/hhac011
- Found by: openalex (`doi:10.1093/rfs/hhac011`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a macroeconomic attention index built from investor information-search data, which no free daily price series can approximate. Only the abstract was available, and it gives no tradable rule beyond conditioning announcement-day returns on that attention.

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
      `python -m pipeline review macro-attention-announce-premium-fisher-2018 --match yes` (or `--match no --note "..."`)
