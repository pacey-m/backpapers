# LLM Sell-Share Market Timing on the Nasdaq-100 (`deepseek-sell-share-timing-zhang-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: Unanimously Bullish: Correlated Bias Among Independent LLM Trading Signals, and Why Per-Call and Portfolio Scoring Disagree (Qiyu Zhang, 2026). https://arxiv.org/abs/2611.38503
- Found by: arxiv (`arxiv:2611.38503#deepseek-sell-share-market-timing`); text used: arXiv HTML (https://arxiv.org/html/2611.38503)
- One of several strategies in this paper: DeepSeek sell-share market timing: Each day, compute the share of DeepSeek's stock calls that are Sells and use it to scale exposure to the Nasdaq-100 (QQQ): a higher Sell share predicted lower 20-day NDX returns. This needs DeepSeek's live calls, so it is also not replicable from prices.
- Model: claude-opus-5-5
- Decision: not_replicable. The signal is the daily share of DeepSeek's live Buy/Sell calls on a list of large US stocks that are Sells. That series exists only in the author's private ledger and cannot be rebuilt from any free price data.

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
      `python -m pipeline review deepseek-sell-share-timing-zhang-2026 --match yes` (or `--match no --note "..."`)
