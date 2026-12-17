# NoLBERT-Mentions Trading on Kalshi Earnings-Call Word Contracts (`nolbert-mentions-kalshi-foley-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: NoLBERT Calls It: What Managers Will Say, and When the Market Knows It (Kevin Foley, Jonathan Hartadi, Shivesh Prakash, Hino Wirachapong Suwanphibun, Swapnil Vatsal, 2026). https://arxiv.org/abs/2611.41813
- Found by: arxiv (`arxiv:2611.41813`); text used: arXiv HTML (https://arxiv.org/html/2611.41813)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy trades Kalshi earnings-call mention contracts using a language model over earnings-call transcripts and Kalshi order-book quotes. Neither the transcripts nor Kalshi prices are available as free daily Yahoo prices, and the instruments are not tradable in this engine.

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
      `python -m pipeline review nolbert-mentions-kalshi-foley-2026 --match yes` (or `--match no --note "..."`)
