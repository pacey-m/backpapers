# LASSO-Selected Price Factors Long-Short Ranking (`lasso-price-factor-ls-li-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: LASSO Regression on Asset Pricing Factor Selection (Shuangqi Li, 2026). https://doi.org/10.54254/2754-1169/2026.ab38913
- Found by: openalex (`doi:10.54254/2754-1169/2026.ab38913`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's 29 factors are mostly fundamentals and cannot be replicated. Its core idea, LASSO selection of factors followed by ranking stocks on predicted next-month return, can be tested with price-only factors on point-in-time S&P 500 members as a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Implement coordinate-descent LASSO with numpy only (soft thresholding, fixed 200 iterations). History is limited to about 500 sessions, so the oldest training factors need 126 sessions of lookback plus 12 months of training and 21 sessions of forward return (about 400 sessions in total). Month-end indices are spaced 21 sessions back from the current date, which is acceptable. Drop stocks with insufficient history. The beta market proxy is the cross-sectional mean daily return of the columns available on the date. Return zero weights if fewer than 50 stocks have complete data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lasso-price-factor-ls-li-2026 --match yes` (or `--match no --note "..."`)
