# Role-Split Multi-LLM Stock Policy (GT-2 Entry, DeepSeek-Sell Exit) (`llm-role-split-me2-zhang-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: Unanimously Bullish: Correlated Bias Among Independent LLM Trading Signals, and Why Per-Call and Portfolio Scoring Disagree (Qiyu Zhang, 2026). https://arxiv.org/abs/2611.38503
- Found by: arxiv (`arxiv:2611.38503`); text used: arXiv HTML (https://arxiv.org/html/2611.38503)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's trading policy (Me2) enters on a game-theoretic combination of daily Buy/Sell calls from three LLMs and exits on DeepSeek's Sell calls. These live LLM outputs cannot be reconstructed from free daily price data, so the core signal is unavailable.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Not an annualised Sharpe ratio. Table VII reports the Me2 dollar-portfolio alpha against NDX as +51% a year (t=+2.00), with an invested-dollar beta of 1.63. Table XV reports a per-lot Sharpe of 0.42 for the simplified DeepSeek-exit rule, which is not annualised.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review llm-role-split-me2-zhang-2026 --match yes` (or `--match no --note "..."`)
