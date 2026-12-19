# World Capital-to-Output Ratio Equity Return Predictability (`world-capital-output-timing-cooper-2013`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: The World Business Cycle and Expected Returns (Ilan Cooper, Richard Priestley, 2013). https://doi.org/10.1093/rof/rfs014
- Found by: openalex (`doi:10.1093/rof/rfs014`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/rof/article-pdf/17/3/1029/26304148/rfs014.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core predictor is the world capital-to-output ratio, built from national capital stock and GDP data (Penn World Table / national accounts). No free daily price series carries it, even approximately.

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
      `python -m pipeline review world-capital-output-timing-cooper-2013 --match yes` (or `--match no --note "..."`)
