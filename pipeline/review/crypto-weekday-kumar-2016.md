# Crypto Day-of-the-Week: Long Early Week, Short Late Week (`crypto-weekday-kumar-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Do the calendar anomalies still exist? Evidence from Indian currency market (Satish Kumar, Rajesh Pathak, 2016). https://doi.org/10.1108/mf-05-2015-0146
- Found by: openalex (`doi:10.1108/mf-05-2015-0146#day-of-the-week-effect-in-crypto`); text used: abstract only (no open full text)
- One of several strategies in this paper: Day-of-the-week effect in crypto: Apply the same weekday rule to BTC-USD, ETH-USD and LTC-USD in equal weights: long for the Monday to Wednesday returns, short for the Thursday and Friday returns and flat at weekends, rebalanced daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The weekday rule needs only the calendar and daily closes of BTC-USD, ETH-USD and LTC-USD. Applying it to crypto is a different market from the paper's currency study, so it is a distinct, if loose, test of the idea.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use t = the last date in the price history and target_weekday = (t + pandas.Timedelta(days=2)).weekday(), with Monday = 0. Values 0-2 give +1/3 each, 3-4 give -1/3 each, and 5-6 give 0 each. Return explicit target weights on every call (including zeros), never 'no change'. Do not shift by only one day: the engine already trades at the next session's close. No warm-up is needed beyond having a price for each coin. If a coin has no price on the decision date, give it weight 0 and leave the others at 1/3.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-weekday-kumar-2016 --match yes` (or `--match no --note "..."`)
