# SPY-Hedged S&P 500 Basket with Objective-Diversified Hedge Ratios (`objective-diversified-hedge-chan-2026`)

- Outcome: **published** on 2026-12-15 (AI-generated, unverified)
- Paper: Objective Diversification of Dynamic Hedging (Brian Sing Fan Chan, Carlin Chun Fai Chu, 2026). https://arxiv.org/abs/2611.10333
- Found by: arxiv (`arxiv:2611.10333`); text used: arXiv HTML (https://arxiv.org/html/2611.10333)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core is an equal-weight combination of five rolling stock-vs-SPY hedge ratios, all computable from daily closes. We test it as an SPY-hedged equal-weight S&P 500 stock portfolio; the ExtraTrees step cannot be run, so only the equal-weight variant is implemented. This is a loose proxy for a hedging paper, not a trading signal from it.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Vectorise the grid search: for each stock compute residual matrices over the 91 beta grid points (stocks x 90 x 81). ES: for each beta take loss L=-e, q = 90th percentile, then ES = q + mean(max(L-q,0))/0.1. Drop stocks with NaNs in the window. The first decision needs 91 closes of history. Check that SPY is excluded from the stock ranking.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review objective-diversified-hedge-chan-2026 --match yes` (or `--match no --note "..."`)
