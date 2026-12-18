# Crypto Delisting Announcement Short Drift (`delisting-short-drift-erden-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Execution-Feasibility Leakage in Automated Backtests: A Crypto Delisting-Drift Case Study (Alperen Uğur Erden, 2026). https://doi.org/10.5281/zenodo.24948057
- Found by: openalex (`doi:10.5281/zenodo.24948057`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy shorts a token for about 48 hours after an exchange announces its delisting. The trigger is an exchange announcement, and the check needs perpetual-future listing history. Neither can be derived from free daily prices.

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
      `python -m pipeline review delisting-short-drift-erden-2026 --match yes` (or `--match no --note "..."`)
