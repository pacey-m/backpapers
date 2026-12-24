# Active Exact-Match Order Proxy for HFT Activity (Shenzhen) (`exact-match-hft-proxy-guo-2026`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Tracking High-Frequency Trading Activity in China and Its Effects on Market Quality (Li Guo, Frank Weikai Li, Ding Qi, Lijian Sun, 2026). https://arxiv.org/abs/2610.33400
- Found by: arxiv (`arxiv:2610.33400`); text used: arXiv HTML (https://arxiv.org/html/2610.33400)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal (active exact-match limit orders identified from reconstructed millisecond-level Level-2 order books of Shenzhen-listed stocks) needs order-level data that no free daily price series can supply. The paper also reports no daily-price trading rule that can be tested.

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
      `python -m pipeline review exact-match-hft-proxy-guo-2026 --match yes` (or `--match no --note "..."`)
