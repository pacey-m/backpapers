# 200-Day Moving Average Rule on Non-Equity Futures (`ma200-futures-brock-1992`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Simple Technical Trading Rules and the Stochastic Properties of Stock Returns (William Brock, Josef Lakonishok, Blake D. LeBaron, 1992). https://doi.org/10.1111/j.1540-6261.1992.tb04681.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1992.tb04681.x#200-day-moving-average-rule-across-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: 200-day moving average rule across futures: Apply the 1-day versus 200-day moving-average rule with a 1% band, long or short, daily and in equal risk-neutral slices, to non-equity futures: ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F, 6B=F and 6A=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The 1/200-day moving-average rule with a 1% band needs only daily prices, and all thirteen listed non-equity futures are available. Applying it to bonds, energy, metals, grains, cattle and currencies gives returns distinct from a stock-index version.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute MA and returns per market on that market's own non-missing closes (drop NaNs column by column, no look-ahead). Return a weight for every market on every call, including 0 for flat ones. The first decision needs no special handling beyond the 200-close requirement. If a market has no price on the decision date, use its last available close for the signal. If any close in the 200-day window is zero or negative, set that market's weight to 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma200-futures-brock-1992 --match yes` (or `--match no --note "..."`)
