# Martingale-CEGAR Rule Admission with Rank-Buffer Portfolio on CSI 300/500 (`martingale-cegar-rules-zhao-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Sequential Admission and Predictive Participation of Symbolic Rules in Self-Evolving Agents under Delayed Feedback (Weiran Zhao, Ting Gao, 2026). https://arxiv.org/abs/2612.26143
- Found by: arxiv (`arxiv:2612.26143`); text used: arXiv HTML (https://arxiv.org/html/2612.26143)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper describes a tradable rank-buffer stock portfolio, but its signal comes from an adaptive symbolic-tree forecaster. That forecaster is fed by an LLM proposer (cached DeepSeek responses) and by licensed A-share panels with turnover, Amihud illiquidity, limit-up/down breadth and ST flags. None of this can be built from free daily closes or from S&P 500 prices.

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
      `python -m pipeline review martingale-cegar-rules-zhao-2026 --match yes` (or `--match no --note "..."`)
