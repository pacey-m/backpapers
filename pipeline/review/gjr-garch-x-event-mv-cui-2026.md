# Event-Augmented GJR-GARCH-X Volatility Forecasts in a Mean-Variance Portfolio (`gjr-garch-x-event-mv-cui-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: Statistical Empowerment Based on the GJR-GARCH Three-Stage Model: An Empirical Investigation (Xuanming Cui, Enxu Liu, Shunzhe Chen, Zhengqi Li, 2026). https://doi.org/10.1051/itmconf/20269301034/pdf
- Found by: openalex (`doi:10.1051/itmconf/20269301034/pdf`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's core signal is an Event Impact Score built from qualitative event descriptions (event dates, types, probabilities and durations) fed into a GJR-GARCH-X volatility model. That needs event and news data no free daily price series provides. A plain GJR-GARCH mean-variance portfolio would only test the paper's event-free benchmark, not its contribution.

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
      `python -m pipeline review gjr-garch-x-event-mv-cui-2026 --match yes` (or `--match no --note "..."`)
