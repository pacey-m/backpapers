# Momentum OR Short-Term Reversal Union Screen, Long-Short S&P 500 (`mom-or-strev-union-ls-sp500-wang-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: The Logic of Factor Portfolios: Boolean Rules, Interactions, and Trading Costs (Ziyao Wang, Svetlozar T. Rachev, Frank J. Fabozzi, 2026). https://arxiv.org/abs/2611.09834
- Found by: arxiv (`arxiv:2611.09834#momentum-or-short-term-reversal-union-screen`); text used: arXiv HTML (https://arxiv.org/html/2611.09834)
- One of several strategies in this paper: Momentum OR short-term reversal union screen: A price-only version of the paper's best three-literal searched rule (Online Appendix OA.4), which is an OR of book-to-market, momentum and short-term reversal; book-to-market is dropped because it needs accounting data. On S&P 500 members, monthly: go long stocks in the top half on 12-1 momentum OR the bottom half on last-month return, and short the stocks that fail both screens, equal-weighted within each leg.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The price-only part of the paper's best searched three-literal rule (OR of momentum and short-term reversal, book-to-market dropped) can be built on point-in-time S&P 500 members with monthly long-short rebalancing. It is a distinct long-short stock rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use ranks via pandas rank(pct=True); top half = pct rank > 0.5 for momentum, bottom half = pct rank <= 0.5 for last-month return. Drop NaN stocks before ranking. If the short leg is empty, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mom-or-strev-union-ls-sp500-wang-2026 --match yes` (or `--match no --note "..."`)
