# Daily MA(1) Return Forecast on Cross-Asset Futures (`ma1-futures-soumith-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Forecasting USD-INR Exchange Rate Volatility: A Comparative Study of ARIMA, EGARCH and ARIMA-EGARCH-ANN Hybrid Model (Dova Soumith and Dr. M. Sravani, 2026). https://ijeponline.com/index.php/journal/article/view/1216
- Found by: openalex (`title:forecasting usd inr exchange rate volatility a comparative study of arima egarch and arima egarch ann hybrid model#ma-1-forecast-on-cross-asset-futures`); text used: open-access PDF (https://ijeponline.com/index.php/journal/article/download/1216/1041), read in memory, references and proofs removed (5,506 characters)
- One of several strategies in this paper: MA(1) forecast on cross-asset futures: The same daily rolling first-order moving-average forecast, long or short by its sign with equal weights, applied to futures across asset classes (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, HE=F).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's rolling MA(1) return forecast needs only daily closes, so its sign can be traded on futures. Equity-index, Treasury, energy, metal, grain and livestock futures give returns distinct from a currency version of the same forecast.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns per column after dropping missing prices, so that holiday gaps in one market do not produce NaNs in the recursion. The grid can be vectorised: keep one residual vector over all theta values and loop once over time, accumulating the squared errors. Build the grid as np.arange(-190, 191) * 0.005. On ties in the sum of squares, take the first minimum. The function returns a full set of target weights on every session, with no 'no change' days.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma1-futures-soumith-2026 --match yes` (or `--match no --note "..."`)
