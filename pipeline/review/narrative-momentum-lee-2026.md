# Narrative Momentum: Rising minus Falling Narrative-Beta Portfolios (`narrative-momentum-lee-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Underreaction to Economic Narratives (Hojoon Lee, Xiaoxia Lou, Gideon Ozik, Ronnie Sadka, 2026). https://doi.org/10.1093/rof/rfag058
- Found by: openalex (`doi:10.1093/rof/rfag058`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is built from the discussion intensity of 55 economic narratives measured in media articles, which is text data that no free daily price series can approximate. The narrative betas, and the portfolios formed from them, cannot be built from prices alone.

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
      `python -m pipeline review narrative-momentum-lee-2026 --match yes` (or `--match no --note "..."`)
