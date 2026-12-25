# Weekly Cross-Asset Futures Reversal (`futures-weekly-reversal-lehmann-1990`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Fads, Martingales, and Market Efficiency (Bruce N. Lehmann, 1990). https://doi.org/10.2307/2937816
- Found by: openalex (`doi:10.2307/2937816#weekly-cross-sectional-reversal-in-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Weekly cross-sectional reversal in futures: At each week-end, rank a diversified set of futures (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F) by their past-week return, scaled by each market's volatility. Buy relative losers and short relative winners with weights proportional to minus the deviation from the average, rebalanced weekly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A weekly cross-sectional reversal across equity-index, Treasury, energy, metal, agricultural, livestock and currency futures needs only daily futures prices. It trades different markets from the stock-based main entry, so its returns should differ.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Find w as the latest date in the history whose ISO (year, week) is earlier than that of t. Do not simply go back 5 rows, because holiday weeks are shorter.

Returns for the 60-day volatility are the last 60 daily returns ending at t. Do not forward-fill missing prices. Treat a market with a non-positive or missing price in the window as ineligible.

To stay within the gross limit despite floating-point rounding, scale to 1.999999. The first decision needs no special handling beyond the eligibility test.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-weekly-reversal-lehmann-1990 --match yes` (or `--match no --note "..."`)
