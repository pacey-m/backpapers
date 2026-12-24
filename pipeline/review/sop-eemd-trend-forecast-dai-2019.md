# Trend-Component Return Forecast Timing of the S&P 500 (EEMD proxy) (`sop-eemd-trend-forecast-dai-2019`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Forecasting stock market returns by combining sum-of-the-parts and ensemble empirical mode decomposition (Zhifeng Dai, Huan Tao Zhu, 2019). https://doi.org/10.1080/00036846.2019.1688244
- Found by: openalex (`doi:10.1080/00036846.2019.1688244`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. The paper's SOP-plus-EEMD return forecast needs earnings and dividend data we lack, so we test a price-only proxy: a smoothed low-frequency trend forecast of SPY's monthly return, turned into a mean-variance weight. This is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end log closes: take the last session of each calendar month. 700 sessions gives about 33 month-ends, which is enough for 18 for the smoothing plus 24 returns, so use as many returns as exist (at least 12). If there is not enough history, hold 0. Variance uses ddof=1. Guard against v = 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sop-eemd-trend-forecast-dai-2019 --match yes` (or `--match no --note "..."`)
