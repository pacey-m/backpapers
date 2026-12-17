# Short-Memory Trend Extrapolation Proxy for LLM Forecasts (QQQ) (`llm-extrapolation-proxy-qqq-liu-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Do Large Language Models Chase Trends? Evidence from Look-Ahead-Free Daily Forecasts of the Nasdaq-100 (Yujing Liu, 2026). https://arxiv.org/abs/2612.04972
- Found by: arxiv (`arxiv:2612.04972`); text used: arXiv HTML (https://arxiv.org/html/2612.04972)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's own rule trades the sign of an LLM forecast, which can't be rebuilt from free price data. The paper shows the LLM forecasts are close to a short-memory extrapolation of the last few daily returns and tests a sign-of-last-return rule as a benchmark, so I test that price-only proxy on QQQ.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are applied from the first date with at least 10 returns. The signal uses the last 10 returns with the most recent weighted 1. Always hold +1 or -1 on QQQ, and keep the previous weight if the signal is exactly 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review llm-extrapolation-proxy-qqq-liu-2026 --match yes` (or `--match no --note "..."`)
