# Multi-Asset ETF TSMOM with 1/3/12-Month Blended Signals (`tsmom-etf-123m-voltarget-lopresti-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Mean Reversion Meets Trend: A Two-Strategy Portfolio with Crisis Protection (Ferdinando Lo Presti, 2026). https://doi.org/10.2139/ssrn.7816561
- Found by: ssrn (`doi:10.2139/ssrn.7816561#multi-asset-etf-tsmom-with-1-3-12-month-signals`); text used: abstract only (no open full text)
- One of several strategies in this paper: Multi-asset ETF TSMOM with 1/3/12-month signals: Eleven liquid ETFs (SPY, QQQ, IWM, EFA, EEM, TLT, IEF, LQD, GLD, DBC, VNQ). Each month-end, average the signs of the 1-, 3- and 12-month returns to set the direction, scale each position to a volatility target, and cap gross exposure at 2.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes an ETF time-series momentum sleeve (1/3/12-month signs, volatility-targeted) that can be built from free daily ETF prices. It is distinct from the paper's IBS mean-reversion main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pct_change over 21/63/252 sessions on adjusted closes. Month-end = last session of each month. Drop any ETF without enough history or with NaN volatility (weight 0). Clip each weight to [-0.5, 0.5] first, then scale all weights down proportionally if the gross exceeds 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tsmom-etf-123m-voltarget-lopresti-2026 --match yes` (or `--match no --note "..."`)
