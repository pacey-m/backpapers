# G10 Carry Trade Re-sorted Daily: Three Highest Rates Against Three Lowest (`carry-g10-dagenais-2020`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Carry Trade and Currency Momentum Strategies: At the daily frequency with the monthly and daily decision intervals (Véronique Dagenais, 2020). https://reflexion.hec.ca/docs/memoires/dagenais_veronique_m2020.pdf
- Found by: openalex (`title:the carry trade and currency momentum strategies at the daily frequency with the monthly and daily decision intervals`); text used: full text (https://reflexion.hec.ca/docs/memoires/dagenais_veronique_m2020.pdf), read in memory, references and proofs removed (11,504 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The thesis's G10 carry trade re-sorted daily can be copied closely, so it is described here. Its headline version adds a loss-exit overlay that next-close execution delays by a day and whose standard deviation is not defined, so it would be a loose copy and is listed first among the other strategies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.98, annual return: 0.0861, annual vol: 0.0881
- Where: Table 12, Panel B (G10 currencies), HML column: daily-rebalanced carry net of bid-ask spreads without the risk-management overlay, November 1983 to May 2019, annualised daily log excess returns. The gross figure in Table 11, Panel B is a Sharpe ratio of 1.17.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1.2, Data)
- Rule 2: found in the paper (Section 2.1, Carry portfolios with daily rebalancing); our own choice: Using central-bank and money-market rate differences in place of forward quotes.
- Rule 3: found in the paper (Section 2.1, Carry portfolios with daily rebalancing); our own choice: Alphabetical ordering of exact ties.
- Rule 4: found in the paper (Section 1.3.1, Monthly frequency)
- Rule 5: found in the paper (Section 2.1, Carry portfolios with daily rebalancing)

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules re-sort only at month-end and hold for a month. The paper's main result is the G10 carry trade re-sorted at every day's close on that day's rate differentials (three highest against three lowest). It should rebalance daily; the data allow this. (the paper: "The optimal carry trade with daily rebalancing is the best performing portfolio")
- The risk-management overlay is missing. Go flat after two consecutive losing days of the long-short portfolio, at least one loss exceeding one standard deviation. Re-enter after one positive day of that portfolio, tracked while flat. The paper does not say how the standard deviation is estimated, so use a past-only estimate, labelled our choice. (the paper: "exit the trading strategy after two days of consecutive losses, with one loss")

## Notes from extraction to coding
Define each currency's differential as foreign rate minus USD rate. Check the sign convention of the engine's pair rate difference: if it is base minus quote, use it as is for XXX_USD pairs and negate it for USD_XXX pairs. Apply the same flip to the weights: a long JPY position is a negative weight on USD_JPY. Return the full target weights on every session (never 'no change'). Gross exposure is exactly 2.0, so guard against floating-point excess over the cap. No price lookback is needed. All nine currencies should have data throughout; if one is missing on a decision date, use floor(n/3) currencies in each leg with weight 1 divided by that number.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-g10-dagenais-2020 --match yes` (or `--match no --note "..."`)
