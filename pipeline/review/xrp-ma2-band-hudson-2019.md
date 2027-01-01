# Ripple 2-Day Moving Average Band Rule (`xrp-ma2-band-hudson-2019`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: Technical trading and cryptocurrencies (Robert S. Hudson, Andrew Urquhart, 2019). https://doi.org/10.1007/s10479-019-03357-1
- Found by: openalex (`doi:10.1007/s10479-019-03357-1#ripple-2-day-moving-average-band-rule`); text used: full text (https://link.springer.com/content/pdf/10.1007/s10479-019-03357-1.pdf), read in memory, references and proofs removed (10,843 characters)
- One of several strategies in this paper: Ripple 2-day moving average band rule: The best in-sample rule for Ripple (MA1: 2/0.001/1): long XRP-USD once the close is at least 0.1% above its 2-day average, short once it is at least 0.1% below, held until the opposite signal, checked daily. It is a one-day signal, so a one-day execution delay would change it materially.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states this Ripple rule (MA1: 2/0.001/1) and reports its results, but it trades on the very close that forms a one-day signal. The engine can only fill XRP a full day later and has no intraday XRP prices, so it would test a different predictive relationship.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.738, annual return: None, annual vol: None
- Where: Table 9, p. 213, Ripple row, rule MA1: 2/0.001/1: annualised Sharpe in the out-of-sample period (first six months of 2018), before transaction costs. The return column's units are unclear, so it is not recorded.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review xrp-ma2-band-hudson-2019 --match yes` (or `--match no --note "..."`)
