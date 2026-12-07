# Narrative-Fragmentation Timing of Stock Anomalies (`narrative-anomaly-timing-oh-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Utility Dynamics and Anomaly Map (Yunseong Oh, 2026). https://doi.org/10.2139/ssrn.7695378
- Found by: ssrn (`doi:10.2139/ssrn.7695378`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's distinctive rule is to time five standard stock anomalies with a measure of narrative fragmentation, which comes from text or news data that daily prices cannot supply. Without that signal, all that is left is plain versions of well-known anomalies, which would not test this paper.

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
      `python -m pipeline review narrative-anomaly-timing-oh-2026 --match yes` (or `--match no --note "..."`)
