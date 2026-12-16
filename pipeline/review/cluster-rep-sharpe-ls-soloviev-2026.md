# Correlation-Cluster Representatives by Sharpe (Long-Short) (`cluster-rep-sharpe-ls-soloviev-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: Large-Scale Streaming Portfolio Optimization with Pauli Correlation Encoding (Vicente P. Soloviev, Josh Kirsopp, 2026). https://arxiv.org/abs/2611.32769
- Found by: arxiv (`arxiv:2611.32769`); text used: arXiv HTML (https://arxiv.org/html/2611.32769)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The tradable core is a rolling correlation clustering of stocks with one representative per cluster chosen by in-window Sharpe, which needs only daily closes. The quantum solver can be replaced by a classical clustering step. I test a long-short version on the point-in-time S&P 500 so the returns differ from the market.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Implement the hierarchical clustering with numpy only: use average linkage on the distance matrix d = 1 - |rho| (the diagonal set to 0), merging the closest pair until 15 clusters remain. Use pandas for the rolling window. Drop stocks with NaNs in the window. The stickiness bonus: long score = Sharpe + 0.025 if the stock was a long last month. Short score = -Sharpe + 0.025 if it was a short last month, and the short pick is the stock with the highest short score. Make sure that a stock is never both the long and the short pick of the same cluster, which is guaranteed with at least 2 stocks. On the first decision, no stickiness applies.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review cluster-rep-sharpe-ls-soloviev-2026 --match yes` (or `--match no --note "..."`)
