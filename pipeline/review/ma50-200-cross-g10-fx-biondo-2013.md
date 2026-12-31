# Daily MACD Long/Short on G10 Currency Pairs (`ma50-200-cross-g10-fx-biondo-2013`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Are Random Trading Strategies More Successful than Technical Ones? (Alessio Emanuele Biondo, Alessandro Pluchino, Andrea Rapisarda, Dirk Helbing, 2013). https://doi.org/10.1371/journal.pone.0068344
- Found by: openalex (`doi:10.1371/journal.pone.0068344#ma-crossover-on-g10-currency-pairs`); text used: full text (https://arxiv.org/html/1303.4351), read in memory, references and proofs removed (8,285 characters)
- One of several strategies in this paper: MA crossover on G10 currency pairs: Long/short 50/200-weekday SMA crossover on EUR_USD, GBP_USD, USD_JPY, AUD_USD, USD_CAD, USD_CHF, equal-weighted, daily rebalance.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The second reader is right that the paper tests only stock indexes, but this entry is deliberately the authors' MACD rule applied unchanged to currencies, which the task allows, and the S&P 500 version is already in the library. The paper has no 50/200 SMA crossover, so none is used and the FX rules stay as they were, with the deviations made explicit.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: Currency market and the six pairs
- Rule 2: found in the paper (Section 3, strategy 5 (MACD)); our own choice: Seeding with the average of the first x closes
- Rule 3: found in the paper (Section 3, strategy 5 (MACD)); our own choice: Seed of the signal line
- Rule 4: found in the paper (Section 3, strategy 5 (MACD)); our own choice: Positions instead of predictions; flat at exactly zero
- Rule 5: found in the paper (Section 4, Results); our own choice: Equal weights of 1/6 per pair

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade six G10 currency pairs, but the paper tests only stock indexes (FTSE UK, FTSE MIB, DAX, S&P 500) and no currencies. The S&P 500 is available, so the MACD long/short should trade it (index or close ETF). The entry's FX 50/200 SMA side strategy does not exist in the paper. (the paper: "We consider four very popular indexes of financial markets")

## Notes from extraction to coding
Compute the EMAs by explicit recursion over the whole price window passed in (up to about 700 sessions), not with pandas ewm defaults, so that the simple-average seed is respected. Drop missing values per pair first. MACD starts at the 26th close, where the 26-session EMA is first defined. The signal line starts at the 9th MACD value, so a pair needs at least 34 closes; with fewer, give it weight 0. Weights stay at 1/6 per pair even when another pair is flat. Return the full target weights on every day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma50-200-cross-g10-fx-biondo-2013 --match yes` (or `--match no --note "..."`)
