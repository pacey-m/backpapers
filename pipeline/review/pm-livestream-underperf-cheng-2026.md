# Portfolio Manager Livestreaming and Subsequent Fund Underperformance (`pm-livestream-underperf-cheng-2026`)

- Outcome: **not_replicable** on 2026-12-19 (AI-generated, unverified)
- Paper: Marketing for Flows, Paying with Alpha: Evidence from Portfolio Manager Livestreaming (Silu Cheng, Yue Hu, Linlin Ma, Zilu Wang, 2026). https://doi.org/10.2139/ssrn.7807123
- Found by: ssrn (`doi:10.2139/ssrn.7807123`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signal is portfolio managers' livestreaming activity in China, and fund-level flows and risk-adjusted returns. None of this is available as free daily price data, and the abstract gives no tradable rule.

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
      `python -m pipeline review pm-livestream-underperf-cheng-2026 --match yes` (or `--match no --note "..."`)
