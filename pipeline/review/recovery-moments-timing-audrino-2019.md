# Market Timing on Ross-Recovered Option-Implied Moments (`recovery-moments-timing-audrino-2019`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: An Empirical Implementation of the Ross Recovery Theorem as a Prediction Device (Francesco Audrino, Robert Huitema, Markus Ludwig, 2019). https://doi.org/10.1093/jjfinec/nbz002
- Found by: openalex (`doi:10.1093/jjfinec/nbz002`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the set of moments of a recovered (physical) distribution, which comes from S&P 500 option-price surfaces via the Ross recovery theorem. No free daily price series can provide this, even approximately.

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
      `python -m pipeline review recovery-moments-timing-audrino-2019 --match yes` (or `--match no --note "..."`)
