# One-Month Reversal Across Futures Markets (`futures-reversal-jegadeesh-1990`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Evidence of Predictable Behavior of Security Returns (Narasimhan Jegadeesh, 1990). https://doi.org/10.1111/j.1540-6261.1990.tb05110.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1990.tb05110.x#one-month-reversal-across-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: One-month reversal across futures: Each month, rank a broad cross-section of futures (equity indices, Treasuries, energy, metals, grains, livestock, currencies) by their past one-month return, scaled by recent volatility. Go long the weakest third and short the strongest third, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's one-month reversal signal needs only past prices and can be applied to a broad cross-section of futures. It trades different instruments from a stock-based main entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes: take the last available row of the history in the previous calendar month and the row for the decision date. Compute daily returns for each future on its own non-missing closes; do not forward-fill before computing volatility. Use returns and ratios only, since prices are back-adjusted. If a ratio involves a non-positive price, treat that future as ineligible. Break score ties by ticker name so the result is deterministic. Instruments that are not selected get weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-reversal-jegadeesh-1990 --match yes` (or `--match no --note "..."`)
