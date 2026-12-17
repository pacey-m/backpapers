# AI-Race Prediction-Market Surprises and Alphabet's Overnight Return (`ai-race-odds-overnight-abdollahzadeh-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Is the AI Crown Worth Anything? Prediction-Market Surprises in the AI Race and Big Tech Stock Prices (Navid Abdollahzadeh, 2026). https://doi.org/10.5281/zenodo.24721019
- Found by: openalex (`doi:10.5281/zenodo.24721019`); text used: open-access PDF (https://zenodo.org/records/24721437/files/AI_Crown_Worth_Anything.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is the overnight change in Polymarket/Kalshi odds on which company leads the LMArena leaderboard, and no free daily price series carries it. The paper is an event study, not a trading rule, but a tradable idea can be read from it: go long or short Alphabet at the open according to the sign of the overnight odds change.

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
      `python -m pipeline review ai-race-odds-overnight-abdollahzadeh-2026 --match yes` (or `--match no --note "..."`)
