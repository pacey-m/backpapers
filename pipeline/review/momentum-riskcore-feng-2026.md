# Weekly Top-10 Stock Momentum with Stops and a Daily Loss Breaker (`momentum-riskcore-feng-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Governed Self-Evolution for Autonomous Investing: A Multi-Agent LLM System with an Invariant Core (Yebo Feng, Jingyang Dai, Liangrui Pan, Nelson Lau, Jiahua Xu, Yang Liu, 2026). https://arxiv.org/abs/2610.30557
- Found by: arxiv (`arxiv:2610.30557`); text used: arXiv HTML (https://arxiv.org/html/2610.30557), references and proofs removed (8,088 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The LLM agent system needs news, filings and model calls, but the paper also backtests its rule-based core with price-only momentum entries, ATR stops and a daily loss breaker. That strategy can be tested on S&P 500 stocks with daily closes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.3, annual return: 0.41, annual vol: None
- Where: Table 11 (Appendix E), momentum entries, 'Full core' row: 2015-2026 backtest on the paper's 80 stocks, CAGR 41%, Sharpe 1.30, max drawdown -33%, 5 bp per side. The universe was chosen in 2026, and the authors say only comparisons between variants are meaningful.

## Notes from extraction to coding
Compute everything statelessly from the price history on each call. For session t-2 in the breaker, use the weekly selection in force at t-2 (its own R, which may be the previous week) with stops evaluated only on closes up to t-2. The selection for a past R should use the columns supplied on the current call, restricted to data up to R. A stop can only trigger from the second session after R, because the first session after R sets the reference price. On R and on the session after it, no stop applies to the new list. Always return the full target vector. If fewer than ten stocks are eligible, hold those available at 9% each. Mean absolute change = mean of |P(s) - P(s-1)| over the 14 sessions ending at R.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momentum-riskcore-feng-2026 --match yes` (or `--match no --note "..."`)
