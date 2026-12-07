# AR(1) Next-Day Return Sign Rule on NVDA and JPM (`ar1-sign-rule-mandal-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: Does News Sentiment Add to Return Forecasts? A Leakage-Controlled Walk-Forward Evaluation with Market-Aligned Labels (Sohom Mandal, 2026). https://arxiv.org/abs/2611.40394
- Found by: arxiv (`arxiv:2611.40394`); text used: arXiv HTML (https://arxiv.org/html/2611.40394)
- Model: claude-opus-5-5
- Decision: replicate. The paper's sentiment signal needs headline text and cannot be replicated. Its trading test also includes a fully specified price-only rule: go long or short NVDA and JPM by the sign of an AR(1) next-day return forecast (Table 6). That rule needs only daily prices, so it is replicated, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 6 reports the AR(1) sign rule (5 bp one-way cost, test windows July 2019 to June 2020) per stock only. NVDA: Sharpe 3.01, annualised return 354.8%. JPM: Sharpe -2.11, annualised return -69.7%. No figure is given for a combined two-stock portfolio, so the fields are left null.

## Notes from extraction to coding
Use split-adjusted prices for both the daily history and today's 15:59 price. NVDA split 4:1 in July 2021 and 10:1 in June 2024, so unadjusted bars would create fake returns. If the intraday bars are unadjusted, rescale today's 15:59 price to match the adjusted daily series, or compute today's return from unadjusted prices on both sides (yesterday's unadjusted close and today's unadjusted 15:59 price). OLS fit: x = returns[:-1], y = returns[1:] within the 500-return window; b = cov(x, y) / var(x), a = mean(y) - b * mean(x). If var(x) is 0, set the target to 0. On holidays and half days, 'close-1' is one minute before that day's close. Each stock's weight is independent: if one stock lacks history, the other still takes its 0.5 weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ar1-sign-rule-mandal-2026 --match yes` (or `--match no --note "..."`)
