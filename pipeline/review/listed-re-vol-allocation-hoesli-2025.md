# Volatility-Based Tactical Allocation across Listed Real Estate Sectors (`listed-re-vol-allocation-hoesli-2025`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: The Volatility of Listed Real Estate in Europe and Portfolio Implications (Martin Edward Ralph Hoesli, Louis Johner, Jackline Kraiouchkina, 2025). https://doi.org/10.1080/08965803.2024.2447214
- Found by: openalex (`doi:10.1080/08965803.2024.2447214`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The volatility-based tactical allocation across real estate sectors can be tested from daily prices using real estate ETFs, although only as a loose proxy. The price-to-NAV signal needs accounting data and is dropped.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns from each ETF's non-missing closes only. Fit on demeaned returns. The likelihood to minimise is sum(log h_t + r_t^2 / h_t). The grid search can be vectorised over (a, b) pairs while looping over time. Break ties by the first pair in grid order (a ascending, then b ascending). If any of the four ETFs has fewer than 252 returns, return all-zero weights. If an ETF has zero or non-finite variance, treat it as ineligible.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review listed-re-vol-allocation-hoesli-2025 --match yes` (or `--match no --note "..."`)
