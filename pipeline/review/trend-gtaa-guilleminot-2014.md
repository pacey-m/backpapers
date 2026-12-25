# Trend-Driven Global Tactical Asset Allocation (`trend-gtaa-guilleminot-2014`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Practical Applications of Risk-versus Trend-Driven Global Tactical Asset Allocation (Benoît Guilleminot, Jean‐Jacques Ohana, Steve Ohana, 2014). https://doi.org/10.3905/pa.2014.2.2.081
- Found by: openalex (`doi:10.3905/pa.2014.2.2.081`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract compares risk-driven and trend-driven global tactical allocation across equities, commodities and bonds, and the trend-driven side can be tested with daily futures prices. The signal and sizing details are not given, so standard trend-following choices are assumed.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end closes as the last available close of each calendar month in the history passed in; on the decision date the current month's close is today's. The 12-months-earlier value is the month-end 12 entries before the current one (13 month-end points needed). Compute daily returns on each future's own non-missing closes. Forward-fill at most a few sessions for a missing close on the decision date; if a market has no recent price, treat it as ineligible.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review trend-gtaa-guilleminot-2014 --match yes` (or `--match no --note "..."`)
