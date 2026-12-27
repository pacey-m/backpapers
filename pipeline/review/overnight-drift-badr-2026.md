# Overnight Drift in US Index ETFs (Close to Open) (`overnight-drift-badr-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Do Profitable Backtests Survive? Evidence from 325 Futures Strategy Variants Across Ten Markets (Khaled Badr, 2026). https://doi.org/10.5281/zenodo.25633414
- Found by: openalex (`doi:10.5281/zenodo.25633414#index-overnight-drift`); text used: open-access PDF (https://zenodo.org/records/25633415/files/do-profitable-backtests-survive.pdf), read in memory, references and proofs removed (3,019 characters)
- One of several strategies in this paper: Index overnight drift: Buy DIA, QQQ and SPY in equal weights just before the close and sell just after the next open, to capture the overnight part of index returns (intraday decisions on ETFs). The paper's futures version is undisclosed and closes within the futures trading day, so this is a close-to-open proxy.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The overnight-drift idea needs only intraday ETF prices and can be tested as a close-to-open holding in DIA, QQQ and SPY. The paper does not disclose its futures entry and exit rules, so this is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision times are "09:31" and "close-1". At close-1 return weights of 1/3 for each of the three ETFs; at 09:31 return zero for all three. No lookback or warm-up is needed, so the first position is opened at the first close-1 decision of the backtest. Do not renormalise the weights if one ETF lacks a bar at a decision time; keep its weight at 1/3 on entry and 0 on exit.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review overnight-drift-badr-2026 --match yes` (or `--match no --note "..."`)
