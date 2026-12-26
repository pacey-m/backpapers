# Volatility Timing Across Futures Markets (`voltiming-futures-foran-2017`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Mutual fund skill in timing market volatility and liquidity (Jason Foran, Niall O’Sullivan, 2017). https://doi.org/10.1002/ijfe.1580
- Found by: openalex (`doi:10.1002/ijfe.1580#volatility-timing-across-futures-markets`); text used: abstract only (no open full text)
- One of several strategies in this paper: Volatility timing across futures markets: Monthly, hold each of ES=F, ZN=F, CL=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F and 6J=F long in an equal 1/10 notional slice only when its exponentially weighted volatility (decay 0.94) is at or below its 504-session average; otherwise that slice is flat.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's volatility-timing idea (lower market exposure when conditional volatility is above normal) can be tested with daily futures prices across several asset classes. It is implemented from the abstract only, as a proxy for what the paper measures in mutual funds.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop NaNs per market before computing returns. `(r**2).ewm(alpha=0.06, adjust=False).mean()` gives the stated recursion; take its square root, then the mean of the last 504 values. Count the 564 minimum on returns. The strategy needs the full history window (about 700 sessions). Always return all ten weights on each month-end, using 0 for flat markets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review voltiming-futures-foran-2017 --match yes` (or `--match no --note "..."`)
