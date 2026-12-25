# Coskewness Long-Short in S&P 500 Stocks (`coskewness-harvey-2000`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Conditional Skewness in Asset Pricing Tests (Campbell R. Harvey, Akhtar R. Siddique, 2000). https://doi.org/10.1111/0022-1082.00247
- Found by: openalex (`doi:10.1111/0022-1082.00247`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Coskewness with the market can be computed from stock and SPY prices alone, so the well-documented long-short sort (long low coskewness, short high coskewness) can be tested on point-in-time S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes are the last available session close of each calendar month in the history passed in; the decision date is the latest month-end. Do not forward-fill across missing months: drop any stock with a NaN at any of the 24 month-ends. If there are fewer than 24 month-ends in the history, return zero weights. Drop stocks whose residual variance is zero. Break ties deterministically by ticker (stable sort on alphabetically ordered columns). SPY may also appear as a column and must be excluded from the ranking.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review coskewness-harvey-2000 --match yes` (or `--match no --note "..."`)
