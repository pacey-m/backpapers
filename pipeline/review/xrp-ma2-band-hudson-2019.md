# Ripple 2-Day Moving Average Band, Long or Short (`xrp-ma2-band-hudson-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Technical trading and cryptocurrencies (Robert S. Hudson, Andrew Urquhart, 2019). https://doi.org/10.1007/s10479-019-03357-1
- Found by: openalex (`doi:10.1007/s10479-019-03357-1#ripple-2-day-moving-average-band-rule`); text used: full text (https://link.springer.com/content/pdf/10.1007/s10479-019-03357-1.pdf), read in memory, references and proofs removed (10,843 characters)
- One of several strategies in this paper: Ripple 2-day moving average band rule: The best in-sample rule for Ripple (MA1: 2/0.001/1): long XRP-USD once the close is at least 0.1% above its 2-day average, short once it is at least 0.1% below, held until the opposite signal, checked daily. It is a one-day signal, so a one-day execution delay would change it materially.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Table 9 names MA1: 2/0.001/1 as Ripple's best in-sample rule and reports its out-of-sample performance, and the appendix defines it in full. It needs only daily XRP closes, but the engine trades one day later than the paper does, which matters for so short a signal.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.738, annual return: None, annual vol: None
- Where: Table 9, Ripple, rule MA1: 2/0.001/1: annualised Sharpe 0.7380 (Sortino 1.2162) in the out-of-sample period, the first six months of 2018, before transaction costs. The table's 'Ann.Return' of 0.0546 is left out because the paper's annualised returns appear not to be scaled to a full year in the usual way.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 6.5, Table 9, Ripple row)
- Rule 2: found in the paper (Appendix, 1. Moving Average Trading Rules, eq. (9))
- Rule 3: found in the paper (Appendix, rule MA1); our own choice: Reading the band 0.001 as a fraction (0.1%).
- Rule 4: found in the paper (Appendix, rule MA1); our own choice: Reading the band 0.001 as a fraction (0.1%).
- Rule 5: found in the paper (Section 4, Performance metrics, below eq. (2))
- Rule 6: our own choice: Holding cash until the first signal occurs.

## Notes from extraction to coding
Using all XRP-USD closes up to the decision date (drop missing values), compute ma = close.rolling(2).mean(). Set signal = +1 where close >= 1.001*ma, -1 where close <= 0.999*ma, and NaN otherwise. Forward-fill it and take the last value; if it is still NaN, the weight is 0. Return the target weight on every daily call. No stops, volatility scaling or other filters.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review xrp-ma2-band-hudson-2019 --match yes` (or `--match no --note "..."`)
