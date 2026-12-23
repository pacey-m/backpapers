# Corporate Bond Fund Flow-Sorted Long-Short (`bond-fund-flow-sort-chen-2016`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: The Behavior of Investor Flows in Corporate Bond Mutual Funds (Yong Jun Chen, Nan Qin, 2016). https://doi.org/10.1287/mnsc.2015.2372
- Found by: openalex (`doi:10.1287/mnsc.2015.2372`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is monthly net investor flows into individual corporate bond mutual funds, computed from fund assets and returns. No free daily price series carries this, and the paper's finding is that flows are subsumed by performance persistence among individual funds, which a few ETFs cannot reproduce.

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
      `python -m pipeline review bond-fund-flow-sort-chen-2016 --match yes` (or `--match no --note "..."`)
