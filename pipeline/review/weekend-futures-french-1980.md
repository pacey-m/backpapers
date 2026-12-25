# Weekend Effect in Treasury and Commodity Futures (`weekend-futures-french-1980`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Stock returns and the weekend effect (Kenneth R. French, 1980). https://doi.org/10.1016/0304-405x(80)90021-5
- Found by: openalex (`doi:10.1016/0304-405x(80)90021-5#weekend-effect-in-treasury-and-commodity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Weekend effect in Treasury and commodity futures: Short ZN=F, ZB=F, CL=F, GC=F, HG=F, ZC=F and ZS=F in equal weights (gross 100%) from the close of the last session of each week to the close of the first session of the next, and stay flat otherwise. Evaluated daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The weekend calendar signal needs only daily settlement prices and known exchange holidays. Applying it to Treasury, energy, metal and grain futures gives a test on different markets from the stock-market main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Do not infer week ends from future rows in the price data; use the rule-based holiday calendar (Easter via the anonymous Gregorian algorithm, Good Friday = Easter Sunday minus 2 days). Compare weeks by ISO (year, week). Check the 'today is last session of week' condition first (weights zero), then the entry condition. Return explicit zero weights, not 'no change', on non-entry days. If a future has no price on the decision date (not yet available or missing), give it zero weight and do not redistribute its 1/7. The first possible entry is the first qualifying decision date in the backtest; no lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekend-futures-french-1980 --match yes` (or `--match no --note "..."`)
