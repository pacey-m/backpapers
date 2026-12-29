# Market Making in Micro E-mini Futures with an E-mini Lead Guard (`es-guard-market-making-zhang-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: When Backtests Lie: Execution Assumptions in Learned Market Making (Sunny Zhang, Katherine Shaw, Manas Kohli, Bosco Yu, 2026). https://arxiv.org/abs/2612.42444
- Found by: arxiv (`arxiv:2612.42444`); text used: full text (https://arxiv.org/html/2612.42444), read in memory, references and proofs removed (3,955 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper is mainly a study of backtest execution assumptions, but it does test passive market-making rules, including a quoting rule where ES leads Micro E-mini. All of them depend on order-by-order book data and millisecond fills, which our engine does not have.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review es-guard-market-making-zhang-2026 --match yes` (or `--match no --note "..."`)
