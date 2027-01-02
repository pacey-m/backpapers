# 3-Day RSI Reversal on Individual Stocks (70/30, Long-Short) (`rsi3-reversal-coe-2010`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Should Individual Investors Use Technical Trading Rules to Attempt to Beat the Market? (Thomas S. Coe, Kittipong Laosethaku, 2010). https://doi.org/10.3844/ajebasp.2010.201.209
- Found by: openalex (`doi:10.3844/ajebasp.2010.201.209#3-day-rsi-overbought-oversold-reversal-70-30-long-short`); text used: full text (https://thescipub.com/pdf/ajebasp.2010.201.209.pdf), read in memory, references and proofs removed (2,866 characters)
- One of several strategies in this paper: 3-day RSI overbought/oversold reversal (70/30), long-short: For each individual US stock, go long when the 3-day Relative Strength Index falls to the oversold level of 30 and short when it rises to the overbought level of 70, holding until the opposite signal. Daily decisions, price-weighted with one share per stock.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests the 3-day RSI 70/30 rule stock by stock with long and short positions, and daily closes are enough to compute it. It is a contrarian signal on a very short horizon, distinct from the 20-day moving average trend rule already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Data section, p. 202); our own choice: S&P 500 members in place of the paper's three indices.
- Rule 2: found in the paper (Relative strength index section, p. 203); our own choice: Using price changes, not price levels, for gains and losses.
- Rule 3: found in the paper (Relative strength index section, p. 203); our own choice: Wilder's recursive smoothing and its seeding; the 3-day length is the paper's.
- Rule 4: found in the paper (Testing section, p. 204); our own choice: No signal when U + D is zero.
- Rule 5: found in the paper (Testing section, p. 204); our own choice: Inclusive thresholds.
- Rule 6: found in the paper (Anticipated trend performance of the moving average indicator, p. 203)
- Rule 7: found in the paper (Testing section, p. 204); our own choice: Scaling to at most 100% gross exposure; the use of adjusted prices.
- Rule 8: found in the paper (Testing section, p. 204); our own choice: Handling of index entries and exits.

## Notes from extraction to coding
Compute the state from history on each call, with no stored state: take roughly the last 260 sessions, compute the RSI for all member columns, map RSI <= 30 to +1, RSI >= 70 to -1 and everything else to NaN, forward-fill, read the last row and set remaining NaN to 0. With alpha = 1/3 the seed's influence vanishes within a few dozen days, so pandas ewm(alpha=1/3, adjust=False) on gains and losses is an acceptable equivalent of the seeded recursion. Leading NaN prices (stock not yet listed) must stay NaN and must not be counted as zero changes. A missing price inside a series should not create a signal. Members with no close on the decision date get zero weight and are left out of the price sum. Do not use a cross-sectional normalisation other than the price sum over all priced members, including those with no position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rsi3-reversal-coe-2010 --match yes` (or `--match no --note "..."`)
