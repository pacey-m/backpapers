# Commodity Futures 52-Week Momentum Long-Short (`commodity-momentum-fuertes-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Risk‐neutral skewness and commodity futures pricing (Ana-María Fuertes, Zhenya Liu, Weiqing Tang, 2022). https://doi.org/10.1002/fut.22308
- Found by: openalex (`doi:10.1002/fut.22308#commodity-momentum-long-short`); text used: full text (https://openaccess.city.ac.uk/id/eprint/27562/1/Risk_Neutral_Skewness_and_Commodity_Futures_Pricing.pdf), read in memory, references and proofs removed (10,030 characters)
- One of several strategies in this paper: Commodity momentum long-short: Each week, sort commodity futures on their average weekly log return over the past 52 weeks. Buy the top quartile and short the bottom quartile.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms and reports a weekly long-short momentum portfolio of commodity futures, based on the past 52 weeks of returns, which our CME futures data can reproduce on 18 of its 21 markets. Its signal differs from the term structure and realized skewness entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1 Data, pp. 9-10); our own choice: Dropping the three unavailable markets and using the engine's front contract and CME look-alikes
- Rule 2: found in the paper (Section 4.1 Data, p. 10); our own choice: Using the next session of the week when Tuesday is a holiday
- Rule 3: found in the paper (Section 4.2.2, equation (6), p. 14); our own choice: Reading the window as ending at the decision date and excluding markets with shorter history
- Rule 4: found in the paper (Section 5.1, p. 16); our own choice: Rounding the quartile size down
- Rule 5: found in the paper (Section 5.1, p. 16); our own choice: The 50% per leg split
- Rule 6: found in the paper (Section 4.2.3, p. 15)

## Notes from extraction to coding
Rebalance is D so that decisions fall on Tuesdays. Return 'no change' on every session except the weekly observation, defined as the first session of each ISO week whose weekday is Tuesday or later (weekday() >= 1). Build the history of weekly observations with the same definition from the daily price frame. Forward-fill a market's missing price to the observation date, but require a real price at or before the observation 52 weeks earlier (53 weekly observations in total). Skip a market if either price is missing or non-positive. Break ranking ties by ticker order so the result is deterministic. If fewer than 4 markets are eligible, hold nothing. The portfolio starts at the first weekly observation in the backtest.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-momentum-fuertes-2022 --match yes` (or `--match no --note "..."`)
