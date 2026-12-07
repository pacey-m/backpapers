# Momentum AND Low-Volatility Boolean Screen (Long-Short) (`mom-lowvol-and-screen-wang-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: The Logic of Factor Portfolios: Boolean Rules, Interactions, and Trading Costs (Ziyao Wang, Svetlozar T. Rachev, Frank J. Fabozzi, 2026). https://arxiv.org/abs/2611.09834
- Found by: arxiv (`arxiv:2611.09834`); text used: arXiv HTML (https://arxiv.org/html/2611.09834)
- Model: claude-opus-5-5
- Decision: replicate. The paper studies decision rules built from median screens on stock signals. Its headline example, an intersection screen of high momentum and low volatility, needs only daily prices and can run on the point-in-time S&P 500. The paper's own tangency portfolio needs accounting signals and ridge weights trained on 1973-2004, so this is a loose, price-only proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the signals only on stocks with complete data over the 253-session window; drop NaNs before ranking. Use pandas rank(method='average') divided by the count of eligible stocks. The volatility literal is 1 when the volatility rank is <= 0.5. Rebalance on the last session of each month. On the first decision date with insufficient history, return all-zero weights. Members that leave the index simply drop out of the next month's target.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mom-lowvol-and-screen-wang-2026 --match yes` (or `--match no --note "..."`)
