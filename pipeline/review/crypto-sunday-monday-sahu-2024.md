# Crypto Weekend Turn: Long Sunday, Short Monday (`crypto-sunday-monday-sahu-2024`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Exploring Calendar Anomalies and Volatility Dynamics in Cryptocurrencies: A Comparative Analysis of Day-of-the-Week Effects before and during the COVID-19 Pandemic (Sonal Sahu, Alejandro Fonseca Ramírez, Jong‐Min Kim, 2024). https://doi.org/10.3390/jrfm17080351
- Found by: openalex (`doi:10.3390/jrfm17080351#crypto-sunday-long-monday-short`); text used: full text (https://www.mdpi.com/1911-8074/17/8/351/pdf?version=1723474734), read in memory, references and proofs removed (12,250 characters)
- One of several strategies in this paper: Crypto Sunday long, Monday short: The paper's headline pandemic-era pattern: hold the studied coins long in equal weights over Sundays and short over Mondays, in cash on other days, with daily rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper trades nothing, but it reports as a headline finding that pandemic-era crypto returns were generally positive on Sundays and negative on Mondays, which daily crypto data can test directly. The rule differs clearly from the existing entry, which trades only individually significant coin-weekday pairs, mostly on other days.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract, p. 1); our own choice: Equal weights, and leaving the slot of a coin without a price in cash.
- Rule 2: found in the paper (Section 3.2, p. 5); our own choice: The one-day execution lag handling comes from the engine, not the paper.
- Rule 3: found in the paper (Section 4, p. 13); our own choice: Trading the pattern as a long equal-weight basket.
- Rule 4: found in the paper (Section 4, p. 14); our own choice: Trading the pattern as a short equal-weight basket.
- Rule 5: our own choice: Holding cash on all other days.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules drop Binance USD and give nine coins 1/9 each. The paper studies ten, including Binance USD, with a negative Monday coefficient. Its wind-down and negative Sunday coefficient don't force exclusion from the studied-coin basket. Include BUSD-USD at 1/10 per coin while price data exist. (the paper: "Binance USD, Bitcoin, Binance Coin, Cardano, Dogecoin, Ethereum,")

## Notes from extraction to coding
Use the weekday of the decision date (Monday=0): Friday (4) gives +1/10 per coin, Saturday (5) gives -1/10 per coin, all other days give 0 for every coin. Always return explicit weights, never 'no change'. No price history is needed beyond the current date. If a coin (in particular BUSD-USD in later years) has no price on the decision date, give it weight 0 and leave the other slots at 1/10 (do not rescale, do not forward-fill a missing price into a position).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-sunday-monday-sahu-2024 --match yes` (or `--match no --note "..."`)
