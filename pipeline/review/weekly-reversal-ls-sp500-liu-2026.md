# Weekly Short-Term Reversal Long-Short on S&P 500 Stocks (`weekly-reversal-ls-sp500-liu-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Do Candlestick Charts Suffice? The Incremental Economic Value of Technical Indicators in Stock Return Prediction (Peng Liu, Yanyan Zheng, 2026). https://arxiv.org/abs/2611.30584
- Found by: arxiv (`arxiv:2611.30584`); text used: arXiv HTML (https://arxiv.org/html/2611.30584)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core model (a CNN on candlestick images, trained on 2013-2018 Chinese data) cannot be built with this engine. Its benchmark weekly short-term reversal long-short portfolio uses only daily closes, so we test that on S&P 500 stocks, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.03, annual return: 0.23, annual vol: None
- Where: Table 4, WSTR column, H-L row, Chinese A-shares 2021-2025, gross of costs, 5-day holding period, equal-weighted deciles.

## Notes from extraction to coding
Use the 5-session return from the closes of the decision date and 5 sessions earlier. Drop NaN columns. Per-leg count is max(5, floor(0.1*N)). Return an empty or no-position target if fewer than 50 valid stocks.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekly-reversal-ls-sp500-liu-2026 --match yes` (or `--match no --note "..."`)
