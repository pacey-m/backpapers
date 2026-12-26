# Fear-State Timing Across Commodity, Treasury and Currency Futures (`fear-state-futures-shah-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Investor Attention, Market Sentiment and Stock Return Predictability in the Indian Equity Market (Ankit Shah, Rakesh Panchal, 2026). https://doi.org/10.20944/preprints202612.2571.v1
- Found by: openalex (`doi:10.20944/preprints202612.2571.v1#fear-state-timing-across-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Fear-state timing across futures: Monthly, for each of GC=F, CL=F, HG=F, ZN=F, ZC=F and 6E=F, use 21-session realised volatility as a price-based fear gauge: short the market when it is in the top third of its last 24 month-end values and long otherwise, with equal gross weight per market.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract links strongly negative sentiment to higher volatility and losses, which can be tested with a price-based fear gauge on daily futures data. It uses different instruments from the main entry and takes long and short positions market by market, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the price history passed to the function. For each market, drop NaNs, compute pct_change, then a rolling(21, min_periods=21).std(). Take the last available value within each calendar month (group by year-month) and keep the last 24, the current month being the decision date. Count values strictly below the latest one; a count of 16 or more means short. If fewer than 24 non-NaN month-end values exist, set the weight to 0. About 525 sessions of history are needed, within the 700 available. Return a weight for all six markets on every monthly call.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fear-state-futures-shah-2026 --match yes` (or `--match no --note "..."`)
