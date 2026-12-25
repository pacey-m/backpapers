# Gold and Equity Minimum-VaR Mix Using Mid-Run Wavelet Scales (`gold-wavelet-minvar-esparcia-2022`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Revisiting the safe haven role of Gold across time and frequencies during the COVID-19 pandemic (Carlos Esparcia, Francisco Jareño, Zaghum Umar, 2022). https://doi.org/10.1016/j.najef.2022.101677
- Found by: openalex (`doi:10.1016/j.najef.2022.101677`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes monthly rebalanced minimum-VaR portfolios of equity indices with gold, estimated on wavelet-filtered returns, which can be built from daily ETF prices. Index choice, wavelet filter and estimation window are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Universe order: SPY, EWU, EWG, EWJ, FXI, GLD. Drop rows with missing prices before computing returns and take the last 267 returns (268 closes). W_j can be computed as 0.5 * (r.rolling(h).mean() - r.rolling(h).mean().shift(h)); take the last 252 rows for both levels. Do not use any centred or forward-looking filter. The weights sum to 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review gold-wavelet-minvar-esparcia-2022 --match yes` (or `--match no --note "..."`)
