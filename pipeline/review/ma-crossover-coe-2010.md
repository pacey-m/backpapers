# 20-Day Moving Average Crossover on Individual Stocks (Long-Short) (`ma-crossover-coe-2010`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Should Individual Investors Use Technical Trading Rules to Attempt to Beat the Market? (Thomas S. Coe, Kittipong Laosethaku, 2010). https://doi.org/10.3844/ajebasp.2010.201.209
- Found by: openalex (`doi:10.3844/ajebasp.2010.201.209`); text used: full text (https://thescipub.com/pdf/ajebasp.2010.201.209.pdf), read in memory, references and proofs removed (2,866 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests long-short technical rules on individual US stocks using only daily prices. The authors present no version as their main one (the 9-day stochastic is only reported as having done best), so the first rule defined in full, the 20-day moving average crossover, is built on the point-in-time S&P 500.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract, p. 201); our own choice: The S&P 500 members replace the paper's three indices.
- Rule 2: found in the paper (Materials and Methods, Testing, p. 204)
- Rule 3: found in the paper (Materials and Methods, Arithmetic moving average, p. 202); our own choice: A close exactly equal to the average gives no new signal.
- Rule 4: found in the paper (Anticipated trend performance of the moving average indicator, p. 203); our own choice: An opposite signal reverses the position rather than only closing it.
- Rule 5: found in the paper (Materials and Methods, Testing, p. 204); our own choice: Gross exposure scaled to 100% of NAV; adjusted closes used as share prices.
- Rule 6: found in the paper (Materials and Methods, Arithmetic moving average, p. 202); our own choice: Execution at the next session's close and closing stocks that leave the index.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry builds the 20-day moving average rule, which the paper reports as losing (-$10.18/share). The authors' best result is the 9-day stochastic, 80-20 filter ($14.91). Build K=100*(close-L9)/(H9-L9), using 9-day intraday low/high including today: long when K is at or below 20, short at or above 80, held until the opposite signal; same price weighting. (the paper: "trading filter resulted in the best overall performances")

## Notes from extraction to coding
Per stock, take diff = close - 20-session rolling mean of close (min 20 observations). Take the sign of diff, treat zeros as missing and forward-fill. A stock has a position only once that sign series has changed at least once (a real crossing); the side is then the latest sign. About 250 sessions of history is ample to find the last crossing. The rule is path-independent given that history, so no stored state is needed. Exclude members with no close on the decision date. Normalise by the sum of prices of the held stocks only, so the sum of absolute weights is 1. Return a full target weight set every day, with zero for stocks no longer members.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma-crossover-coe-2010 --match yes` (or `--match no --note "..."`)
