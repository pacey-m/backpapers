# Post-Environmental-Event Reversal Following Institutional Trading (China) (`env-event-institutional-reversal-wei-2019`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Institutional investors' attention to environmental information, trading strategies, and market impacts: Evidence from China (Ping Wei, Xiaodan Mao, Xiaohong Chen, 2019). https://doi.org/10.1002/bse.2387
- Found by: openalex (`doi:10.1002/bse.2387`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy is built on dated negative environmental-event announcements for Chinese listed firms and on institutional order-level intraday trading data. No free daily price series can approximate either input.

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
      `python -m pipeline review env-event-institutional-reversal-wei-2019 --match yes` (or `--match no --note "..."`)
