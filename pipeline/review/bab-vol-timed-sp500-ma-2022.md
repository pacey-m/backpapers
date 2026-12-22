# Volatility-Timed Betting-Against-Beta on S&P 500 Stocks (`bab-vol-timed-sp500-ma-2022`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Timing the volatility risk of beta anomaly: Evidence from hedge fund strategies (Tianyi Ma, Kai‐Hong Tee, Baibing Li, 2022). https://doi.org/10.1016/j.irfa.2022.102095
- Found by: openalex (`doi:10.1016/j.irfa.2022.102095`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1057521922000667/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes hedge funds timing the volatility risk of a betting-against-beta (BAB) strategy. We can test this directly as a BAB long-short on S&P 500 stocks, with exposure scaled down when the BAB portfolio's own realised or downside volatility is high.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with missing data in the 252-session window. Quintile size is floor(n/5). The hypothetical BAB return series uses the current base weights applied to past returns of those stocks. If the risk measure is 0 or NaN, use scale 1. On the first decision with insufficient history, return no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bab-vol-timed-sp500-ma-2022 --match yes` (or `--match no --note "..."`)
