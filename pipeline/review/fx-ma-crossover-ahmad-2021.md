# Dollar 5/15-Day Moving Average Crossover against the Euro and Yen (`fx-ma-crossover-ahmad-2021`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Using algorithmic trading to analyze short term profitability of Bitcoin (Iftikhar Ahmad, Muhammad Ovais Ahmad, Mohammed A. Alqarni, Abdulwahab Ali Almazroi, Muhammad Imran Khan Khalil, 2021). https://doi.org/10.7717/peerj-cs.337
- Found by: openalex (`doi:10.7717/peerj-cs.337#moving-average-crossover-on-the-euro-and-yen`); text used: full text (https://pmc.ncbi.nlm.nih.gov/articles/PMC7959592/), read in memory, references and proofs removed (7,116 characters)
- One of several strategies in this paper: Moving average crossover on the euro and yen: The paper's VLMA(5, 15, 0.01) rule on daily EUR_USD and USD_JPY within 15-day trading periods: buy the foreign currency when the 5-day average crosses the 15-day average upward by the 1% band, and return to dollars on the opposite crossing or at the end of the period.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a 5/15-day moving-average rule with a 1% band on the euro and yen, which daily currency pairs can reproduce. Its series are currency units per dollar and it earns when that series rises, so a buy is a long-dollar position, on different instruments from the Bitcoin entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Results, positive and negative returned transactions); our own choice: Splitting the portfolio into two halves
- Rule 2: found in the paper (Research Questions and Data Set, Data); our own choice: Use of sessions from before the trading period in the averages
- Rule 3: found in the paper (Abstract); our own choice: Non-overlapping weekday blocks anchored on 3 January 2011
- Rule 4: found in the paper (Moving average based rules); our own choice: No new entry on sessions 14 and 15
- Rule 5: found in the paper (Moving average based rules); our own choice: Repeat trades within a period
- Rule 6: found in the paper (Evaluation criterion); our own choice: Forced exit at the end of the period instead of discarding unmatched trades
- Rule 7: our own choice: Equal halves, weights and trading only on changes

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules average dollar prices and buy the foreign currency. The paper's series is foreign units per dollar; profit means selling that series higher than bought. Average USD_JPY and 1/EUR_USD; an upward band crossing should go long that series (long USD_JPY +0.5, short EUR_USD -0.5), exiting on the downward crossing or period end. (the paper: "A single data point represents the amount of currency that can be purchased")

## Notes from extraction to coding
Signal series per half: yen s = USD_JPY; euro s = 1 / EUR_USD. Long state maps to +0.5 USD_JPY (yen half) and -0.5 EUR_USD (euro half). Get the period position from the date itself, not from row counts: n = np.busday_count('2011-01-03', date); block = n // 15; session = n % 15 + 1. Floor division works for dates before or after the anchor. Compute the target statelessly: for each half, start flat and replay the sessions of the current block up to today (sessions 1 to 13), setting long on an upward band crossing and flat on a downward one. If today's session is 14 or 15, the target is flat. A crossing compares today's averages with the previous session's, which may lie in the previous block. Compare today's targets with the previous session's targets and return no change if both are equal, except on the first call, where the current targets should be sent. At least 16 values are needed before any signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-ma-crossover-ahmad-2021 --match yes` (or `--match no --note "..."`)
