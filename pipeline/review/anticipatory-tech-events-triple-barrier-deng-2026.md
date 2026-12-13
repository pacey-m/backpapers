# Anticipatory Oversold Events with Triple-Barrier Exits (Primary Stage Only) (`anticipatory-tech-events-triple-barrier-deng-2026`)

- Outcome: **published** on 2026-12-13 (AI-generated, unverified)
- Paper: Can AI Reduce Risk in Anticipatory Medium-Term Quantitative Trading? (Yue Deng, 2026). https://arxiv.org/abs/2612.08107
- Found by: arxiv (`arxiv:2612.08107`); text used: arXiv HTML (https://arxiv.org/html/2612.08107)
- Model: claude-opus-5-5
- Decision: replicate. The paper's secondary stage is a trained deep-learning and foundation-model ensemble that the engine cannot reproduce. Its primary stage, though, is an explicit, price-only rule: buy near oversold turning points using RSI, Bollinger and MACD events and exit with volatility-scaled triple barriers. That rule can be tested on daily closes of the paper's ETFs as a low-confidence proxy without the AI filter.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports classification metrics (AP, PR-AUC, take rates) and live-account cumulative returns in Figure 1, but no Sharpe ratio for a strategy specification.

## Notes from extraction to coding
Use the engine's entry date and entry price for open positions. Recompute sigma at the session just before the entry date from the price history, so no state needs to be stored. Count the 20-session holding period in sessions from the entry date (the fill session). On days with no entries and no exits, return 'no change'. Positions that are not exited keep their 0.10 weight; do not rebalance them back to 0.10 as prices drift (return the current weights unchanged for held names if the engine requires full weights). Compute the indicators only once at least 60 sessions of history exist for an ETF. Skip ETFs with NaN prices on the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review anticipatory-tech-events-triple-barrier-deng-2026 --match yes` (or `--match no --note "..."`)
