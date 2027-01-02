# Bitcoin EMA 28/59 Crossover (Long or Cash) (`ema-crossover-btc-li-2023`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Profitability and Data-Snooping Tests of Four Technical Trade Strategies for Cryptocurrency Pair BTC/USDT and ETH/USDT in Cryptocurrency Markets During 2022–2023 (Wei Li, Xinwan Wang, Zigan Wang, Mengxin Yang, 2023). https://doi.org/10.33423/jaf.v23i4.6453
- Found by: openalex (`doi:10.33423/jaf.v23i4.6453`); text used: full text (https://articlegateway.com/index.php/JAF/article/download/6453/6095), read in memory, references and proofs removed (2,462 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests long-or-cash technical trading rules on daily Bitcoin and Ether prices, and they need only daily closes. Its headline best rule, an EMA 28/59 crossover on BTC, can be built as reported.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.379, annual return: 0.09767, annual vol: None
- Where: Table 2, column (1), p. 127: emac(28, 59) on daily BTC/USDT over the whole sample (Jan 2022 to Jun 2023), the best of 217 rules; not significant after the reality check and stepwise tests.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Introduction, p. 108)
- Rule 2: found in the paper (Profitability Over the Whole Sample, BTC/USDT, p. 126); our own choice: Seeding the recursion with the simple average of the first span closes.
- Rule 3: found in the paper (The Empirical Performance of Trading Strategy, p. 126); our own choice: Keeping the current position on an exact tie; no band or confirmation delay, as none is given for the EMAC grid.
- Rule 4: found in the paper (The Empirical Performance of Trading Strategy, p. 126); our own choice: Reading a position size of 1 as 100% of capital; the estimate of time out of the market.
- Rule 5: found in the paper (The Empirical Performance of Trading Strategy, p. 126)

## Notes from extraction to coding
Request all available history (expanding window) so the EMAs are fully warmed up; data from 2015 is enough for a start on 2018-01-01. Seed each EMA with the mean of the first 'span' valid closes, then recurse; pandas ewm alone would seed differently, so implement the seed explicitly or by replacing the first values with the SMA before ewm(alpha=a, adjust=False). Drop NaN closes before computing. If fewer than 59 closes exist, stay in cash. The state on the first decision date is long if fast > slow, else cash. Return 'no change' when the target equals the current position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ema-crossover-btc-li-2023 --match yes` (or `--match no --note "..."`)
