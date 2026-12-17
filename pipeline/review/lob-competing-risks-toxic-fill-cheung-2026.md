# Limit Order Toxic-Fill Cancellation via Competing-Risks Survival Model (`lob-competing-risks-toxic-fill-cheung-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Adverse Selection and Fill Timing in Limit Orders: A Dynamic Competing-Risks Framework (Chun Hin Cheung, Guanqiao Feng, Shravanth Srinivas, Bhiksha Ramakrishnan, 2026). https://arxiv.org/abs/2612.12087
- Found by: arxiv (`arxiv:2612.12087`); text used: arXiv HTML (https://arxiv.org/html/2612.12087)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy manages passive limit orders using deep survival models trained on nanosecond Nasdaq market-by-order data and 5-level order-book snapshots. It is an execution-quality tool, not a daily-price strategy, and free daily or 1-minute bars cannot reproduce it.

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
      `python -m pipeline review lob-competing-risks-toxic-fill-cheung-2026 --match yes` (or `--match no --note "..."`)
