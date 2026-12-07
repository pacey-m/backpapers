# HAR Volatility Timing of Sector Portfolios (`har-sector-vol-timing-almansour-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Climate Transition and Digital Asset Information in Forecasting European Sector Volatility: Signal Versus Noise (Bashar Yaser Almansour, Seyed Amirhossein Shojaei, Firas Armosh, Bernard Ofosu Boateng, 2026). https://doi.org/10.3390/risks14110264
- Found by: openalex (`doi:10.3390/risks14110264`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper is mainly about forecasting, but it also evaluates volatility-timing strategies that scale sector exposure by HAR volatility forecasts. The benchmark HAR model with market volatility and the VIX can be estimated from daily prices, so we test the timing rule on liquid sector ETF proxies. Only the abstract is available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log returns ln(P_t/P_{t-1}). Build the 5-session blocks backwards from the decision date, so the last block ends today; drop the incomplete oldest block. Each training row needs 13 blocks of lags plus 1 target block, so with 104 rows you need about 118 blocks (590 sessions); at the start of 2018 there are roughly 750 sessions since 2015, which is enough. Guard against zero RV before taking logs by adding a floor of 1e-10. Align ^VIX to each block's last session and forward-fill any missing VIX value. Solve OLS with numpy.linalg.lstsq. s2 = sum of squared residuals / (n - k), where k = 6 parameters. Weights for SPY and ^VIX are always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review har-sector-vol-timing-almansour-2026 --match yes` (or `--match no --note "..."`)
