# Daily MA(1) Forecast Trading in Currencies (`fx-ma1-forecast-soumith-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Forecasting USD-INR Exchange Rate Volatility: A Comparative Study of ARIMA, EGARCH and ARIMA-EGARCH-ANN Hybrid Model (Dova Soumith and Dr. M. Sravani, 2026). https://ijeponline.com/index.php/journal/article/view/1216
- Found by: openalex (`title:forecasting usd inr exchange rate volatility a comparative study of arima egarch and arima egarch ann hybrid model`); text used: open-access PDF (https://ijeponline.com/index.php/journal/article/download/1216/1041), read in memory, references and proofs removed (5,506 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's preferred model, a moving-average-of-order-one forecast of daily exchange-rate returns, needs only daily prices and can be traded on the sign of the forecast. USD-INR is not available, so the rule is tested on G10 currency pairs as a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Run the error recursion once over time, vectorised across the whole theta grid (and across pairs if convenient), so daily re-estimation stays fast. Build the grid with integers, for example np.arange(-190, 191) / 200, so it is exact. On ties in the sum of squares take the first theta in ascending order. Use the last 651 non-missing closes of each pair. Weights refer to the pair as quoted: for USD_xxx a positive weight is long dollars.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-ma1-forecast-soumith-2026 --match yes` (or `--match no --note "..."`)
