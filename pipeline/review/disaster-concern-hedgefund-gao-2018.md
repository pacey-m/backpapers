# Hedge Fund Exposure to a Rare Disaster Concern Index (`disaster-concern-hedgefund-gao-2018`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Do Hedge Funds Exploit Rare Disaster Concerns? (George P. Gao, Pengjie Gao, Zhaogang Song, 2018). https://doi.org/10.1093/rfs/hhy027
- Found by: openalex (`doi:10.1093/rfs/hhy027`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal needs OTM put prices on sector indices to build the disaster concern index, and individual hedge fund return histories to estimate each fund's covariation with it. Neither is available from free daily closing prices, and the abstract gives no price-only proxy.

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
      `python -m pipeline review disaster-concern-hedgefund-gao-2018 --match yes` (or `--match no --note "..."`)
