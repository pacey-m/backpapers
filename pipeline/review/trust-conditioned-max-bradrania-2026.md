# Trust-Conditioned MAX Lottery Anomaly (`trust-conditioned-max-bradrania-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Trust and lottery-related anomalies (Reza Bradrania, Ya Gao, 2026). https://doi.org/10.1016/j.iref.2026.106078
- Found by: openalex (`doi:10.1016/j.iref.2026.106078`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is the MAX effect conditioned on state-level social trust, which needs survey-based trust measures and firm headquarters locations. Neither can be built from free daily price data. The unconditional MAX effect is already in the library as a separate entry.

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
      `python -m pipeline review trust-conditioned-max-bradrania-2026 --match yes` (or `--match no --note "..."`)
