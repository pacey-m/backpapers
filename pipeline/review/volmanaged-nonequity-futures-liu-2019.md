# Volatility-Managed Non-Equity Futures (Real-Time Scaling) (`volmanaged-nonequity-futures-liu-2019`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Volatility-Managed Portfolio: Does It Really Work? (Fang Liu, Xiaoxiao Tang, Guofu Zhou, 2019). https://doi.org/10.3905/jpm.2019.1.107
- Found by: openalex (`doi:10.3905/jpm.2019.1.107#volatility-managed-non-equity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Volatility-managed non-equity futures: Apply the same past-data-only inverse-variance monthly scaling to long positions in futures outside equities (ZN=F, ZB=F, CL=F, GC=F, HG=F, ZC=F, ZS=F, 6E=F, 6J=F), with equal capital per market and gross exposure capped at 2.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's past-data-only inverse-variance scaling can be computed from daily futures settlements. Applying it to bond, energy, metal, grain and currency futures gives returns distinct from the main stock-market entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute each market's returns on its own non-missing prices (drop NaNs before pct_change). Drop non-finite returns. The decision date's month counts as complete because decisions are made on its last session. Monthly return = last close of month m / last close of month m-1 - 1. The pair for month m uses the variance of month m-1, and both must be valid calendar months that are consecutive. Use ddof=0 for the within-month variance and ddof=1 for the two standard deviations used in c. If either standard deviation is zero or non-finite, give that market weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review volmanaged-nonequity-futures-liu-2019 --match yes` (or `--match no --note "..."`)
