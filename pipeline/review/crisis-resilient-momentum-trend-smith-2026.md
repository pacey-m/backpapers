# Crisis-Resilient Top-15 Momentum with Trend-Based Treasury/Gold Switch (`crisis-resilient-momentum-trend-smith-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: A Crisis-resilient Momentum and Multi-asset Trend Strategy (Jacob Smith, 2026). https://doi.org/10.2139/ssrn.7714398
- Found by: ssrn (`doi:10.2139/ssrn.7714398`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The strategy's signals come from prices only: stock momentum, stock volatility, the market's trend, market volatility and the stock-bond correlation. It can therefore be tested on the point-in-time S&P 500 universe, with SPY as the trend signal and TLT/GLD as the safe havens. Only the abstract is available, so the unstated details are our assumptions and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
SPY is a signal only: its weight must always be 0. If fewer than 15 stocks pass the filters (should not happen), use all that pass; if fewer than 10 pass, the 10% cap is infeasible, so leave the weights uncapped. Use simple daily returns for volatility and correlation. Drop stocks with NaN prices in the 253-session window before ranking. If TLT's or GLD's data is missing on a date, use the other haven. The first decision requires at least 253 sessions of history for SPY and for the stocks.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crisis-resilient-momentum-trend-smith-2026 --match yes` (or `--match no --note "..."`)
