# Long-Short Asset Classes on Variance Risk Premium and Risk-Regime Forecasts (`vrp-regime-gtaa-luo-2013`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Dynamic allocation: extremes, tail dependence, and regime Shifts (Luo, Yin, Sheng Wang, Javed Jussa, 2025). https://doi.org/10.48550/arxiv.2506.12587
- Found by: openalex (`arxiv:2506.12587#vrp-and-risk-regime-gtaa`); text used: arXiv PDF (https://arxiv.org/pdf/2506.12587), read in memory, references and proofs removed (4,465 characters)
- One of several strategies in this paper: VRP and risk-regime GTAA: Monthly, forecast each of the 11 asset-class ETFs' next-month return by regressing past monthly returns on the lagged variance risk premium (squared ^VIX against realised S&P 500 variance, signed as implied minus realised) and a high-risk-regime dummy. Go long the highest forecasts and short the lowest.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal needs only the VIX, S&P 500 returns and asset-class prices, all available daily, and the regime model can be approximated from those prices. It is a long-short return forecast, distinct from a risk-based allocation entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop sessions where an input is missing before computing returns for the signals (forward-fill ^VIX and ^GSPC at most a few sessions). The first return of the history is undefined, so the 60-return seed uses returns 1-60, and the recursion starts at return 61. Break forecast ties by the order of the traded list. Use numpy.linalg.lstsq. The regression pairs must be adjacent calendar month-ends. If VRP or risk cannot be computed at the decision date, return all zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vrp-regime-gtaa-luo-2013 --match yes` (or `--match no --note "..."`)
