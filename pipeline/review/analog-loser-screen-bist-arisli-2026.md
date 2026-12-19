# Similarity-based Loser Screen at Statement Releases (Borsa Istanbul) (`analog-loser-screen-bist-arisli-2026`)

- Outcome: **not_replicable** on 2026-12-19 (AI-generated, unverified)
- Paper: Picking Losers: Similarity-based Forecasts of Stock Returns at Financial-statement Releases (Hamza Emre Arisli, 2026). https://doi.org/10.2139/ssrn.7801780
- Found by: ssrn (`doi:10.2139/ssrn.7801780`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal compares each stock's accounting and return measures at financial-statement releases with similar past releases, which needs point-in-time fundamentals for Borsa Istanbul. Free daily Yahoo prices cannot supply this, and the market is outside the engine's universes.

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
      `python -m pipeline review analog-loser-screen-bist-arisli-2026 --match yes` (or `--match no --note "..."`)
