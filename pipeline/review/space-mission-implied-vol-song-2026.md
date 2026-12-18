# Pre-Mission Implied Volatility Premium for Commercial Space Issuers (`space-mission-implied-vol-song-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Repetition, Weighting, and the Pricing of Technical Event Risk: Evidence from Commercial Space Options (Chengze Song, Zequn Song, 2026). https://doi.org/10.54254/2754-1169/2026.39251
- Found by: openalex (`doi:10.54254/2754-1169/2026.39251`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy needs options-implied volatility for four space issuers plus a schedule of mission dates and independent-news screens. No free daily price series provides these.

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
      `python -m pipeline review space-mission-implied-vol-song-2026 --match yes` (or `--match no --note "..."`)
