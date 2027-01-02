# 10/20-Day Moving Average Crossover on the Dollar against the Euro and Yen (`ma-crossover-fx-fiess-1999`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Technical Analysis in the Foreign Exchange Market: A Cointegration-Based Approach (Norbert M. Fiess, Ronald R. MacDonald, 1999). https://doi.org/10.17578/3-3-1
- Found by: openalex (`doi:10.17578/3-3-1#10-20-day-moving-average-crossover`); text used: full text (https://doi.org/10.17578/3-3-1), read in memory, references and proofs removed (5,036 characters)
- One of several strategies in this paper: 10/20-day moving average crossover: Daily trend rule on EUR_USD (for the mark) and USD_JPY using closes only: long the dollar while its 10-day moving average is above its 20-day moving average, short while it is below.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define a 10/20-day moving average rule on USD/DEM and USD/JPY and report its returns, and it needs only daily closes of currency pairs. It is a trend signal, distinct from the library's contrarian stochastic entry from the same paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: No Sharpe ratio is reported. Table 7, MA 10/20 column (column order inferred from the flattened table), annual rate including transaction costs and net interest: -5.29% for USDDEM and 6.75% for USDJPY. The paper gives no combined figure for the two currencies.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section III, Data Sources and Preliminary Statistics); our own choice: The euro, inverted to a dollar price, stands in for the German mark.
- Rule 2: found in the paper (Section VI, description of the MA10/20 model); our own choice: Simple (unweighted) moving average.
- Rule 3: found in the paper (Section VI, description of the MA10/20 model)
- Rule 4: found in the paper (Section VI, footnote 18); our own choice: Handling of exactly equal averages and of the time before any signal.
- Rule 5: found in the paper (Section VI, profitability calculation); our own choice: Equal 50% split of NAV between the two currencies.

## Notes from extraction to coding
Build the dollar-price series for the euro as 1 / EUR_USD before averaging; do not average EUR_USD and flip the result. Use only the last 20 available closes of each pair (drop missing values per pair). The first decision with 20 closes sets the position directly from the order of the averages, with no need to wait for a fresh cross. Warm-up uses history before 2018-01-01, so positions exist from the start of the test. Return 'no change' on days when neither pair's side changes; when either side changes, return both target weights (+/-0.5).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma-crossover-fx-fiess-1999 --match yes` (or `--match no --note "..."`)
