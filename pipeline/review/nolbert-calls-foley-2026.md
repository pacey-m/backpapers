# NoLBERT-Calls: Point-in-Time Earnings-Call Encoder (`nolbert-calls-foley-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: NoLBERT-Calls: Reading Earnings Calls Without Hindsight (Kevin Foley, Jonathan Hartadi, Shivesh Prakash, Hino Wirachapong Suwanphibun, Swapnil Vatsal, 2026). https://arxiv.org/abs/2611.19849
- Found by: arxiv (`arxiv:2611.19849`); text used: arXiv HTML (https://arxiv.org/html/2611.19849)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper builds a point-in-time language encoder for earnings calls and evaluates it on answer retrieval. It does not test a trading strategy, and any trading use would need licensed call transcripts and a trained transformer, neither of which free daily prices can supply.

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
      `python -m pipeline review nolbert-calls-foley-2026 --match yes` (or `--match no --note "..."`)
