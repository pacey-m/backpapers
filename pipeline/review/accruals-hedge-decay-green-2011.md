# Accruals Anomaly Hedge Portfolio (Decay Study) (`accruals-hedge-decay-green-2011`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Going, Going, Gone? The Apparent Demise of the Accruals Anomaly (Jeremiah Green, John R. M. Hand, Mark T. Soliman, 2011). https://doi.org/10.1287/mnsc.1110.1320
- Found by: openalex (`doi:10.1287/mnsc.1110.1320`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper studies Sloan's accruals hedge strategy, whose signal is balance-sheet accruals scaled by assets. Daily prices cannot supply or approximate that, so it is listed for reference only.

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
      `python -m pipeline review accruals-hedge-decay-green-2011 --match yes` (or `--match no --note "..."`)
