# 12-Month Own-Trend Switch Between US Equities and T-Bills (`us-market-12m-trend-lee-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Momentum as a Market Regularity: Historical Evidence, Distinct Signals, and Portfolio Value (Sungkyu Lee, 2026). https://doi.org/10.2139/ssrn.7707479
- Found by: ssrn (`doi:10.2139/ssrn.7707479`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a simple, fully price-based rule: hold the US stock market when its own trailing 12-month return is positive, otherwise hold Treasury bills, rebalanced monthly. It can be tested directly with SPY, using SHY as the T-bill proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes: resample the price history to the last available session of each month. Compare the current month-end close with the close at the month-end 12 months before. If fewer than 13 month-end observations are available, hold 100% SHY, or skip until the warm-up is complete; the engine's warm-up should normally cover this. Treat ties (equal returns) as risk-off (SHY). Weights are always exactly {SPY: 1, SHY: 0} or {SPY: 0, SHY: 1}.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review us-market-12m-trend-lee-2026 --match yes` (or `--match no --note "..."`)
