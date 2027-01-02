# S&P 500 Futures: 5/10-Day Moving-Average Shock Breakout with a 4% Band (`sp500fut-ma5x10-band4-goulet-2004`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Gauging the Success of Technical Trading Strategies in the S&P 500 Index Futures Market (Martin Goulet, 2004). http://hdl.handle.net/1866/249
- Found by: openalex (`title:gauging the success of technical trading strategies in the s p 500 index futures market#short-term-moving-average-crossover-5-vs-10-days-4-band`); text used: full text (https://umontreal.scholaris.ca/server/api/core/bitstreams/4fc2c366-9b1f-4486-ae96-0b49c15bdd0e/content), read in memory, references and proofs removed (2,400 characters)
- One of several strategies in this paper: Short-term moving-average crossover (5 vs 10 days, 4% band): Table 7, rule 3898: on S&P 500 futures (ES=F), checked daily, go long when the 5-day average is more than 4% above the 10-day average and short when it is more than 4% below, otherwise keep the position. No delay and no fixed holding period.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The thesis fully defines this rule (Table 7, rule 3898, plus its moving-average algorithm) on S&P 500 futures, which ES=F copies. It shares the main entry's rule family, but its 5/10-day horizon reacts only to violent short-term moves rather than to the long trend, so its positions differ from the 200-day rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section V, Empirical Analysis (data construction)); our own choice: ES=F with the engine's front-contract roll stands in for the paper's nearest-to-expiry series.
- Rule 2: found in the paper (Table 7, specifications of the nine best rules (dummy 2))
- Rule 3: found in the paper (Algorithm & Parameters, Basic Moving Average Rule)
- Rule 4: found in the paper (Algorithm & Parameters, Basic Moving Average Rule)
- Rule 5: found in the paper (Algorithm & Parameters, Basic Moving Average Rule); our own choice: Starting flat at the first price of our data.
- Rule 6: found in the paper (Algorithm & Parameters, Parameters of Technical Trading Rules; values for rule 3898 in Table 7)
- Rule 7: found in the paper (Section V, Empirical Analysis); our own choice: Sizing the position at 100% of NAV instead of one contract.

## Notes from extraction to coding
Compute the state without relying on memory between calls: over the whole ES=F close history passed in, form the 5- and 10-session rolling means, mark +1 where fast > 1.04*slow and -1 where fast < 0.96*slow, forward-fill, and take the last value (0 if no signal yet). Drop NaN closes before the rolling means. Request all available history, not a short window, because the last signal may be years old. No extra warm-up should delay the start beyond the 10 closes needed. Return the weight (+1, -1 or 0) for ES=F. Few or no trades over long stretches is expected and is not a bug.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sp500fut-ma5x10-band4-goulet-2004 --match yes` (or `--match no --note "..."`)
