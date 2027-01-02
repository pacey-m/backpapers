# Same-Weekday Stock Return Seasonality (Long-Short) (`same-weekday-seasonality-keloharju-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Return Seasonalities (Matti Keloharju, Juhani T. Linnainmaa, Peter Mikael Nyberg, 2016). https://doi.org/10.1111/jofi.12398
- Found by: openalex (`doi:10.1111/jofi.12398#day-of-the-week-stock-return-seasonality-long-short`); text used: full text (https://www.nber.org/papers/w20815.pdf), read in memory, references and proofs removed (6,511 characters)
- One of several strategies in this paper: Day-of-the-Week Stock Return Seasonality (Long-Short): Daily rebalanced, value-weighted long-short portfolio of individual US stocks (S&P 500 members here) sorted on their average past return on the same weekday over up to 20 years: long the highest, short the lowest.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state and report a daily value-weighted long-short stock portfolio sorted on past same-weekday returns, which can be built on S&P 500 members from free daily data. It differs from the monthly entry in signal and horizon, and the paper reports a correlation of only 0.05 between the two.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.4.4, p. 30); our own choice: The one-session lag between decision and fill, and the use of the scheduled holiday calendar, come from the engine.
- Rule 2: found in the paper (Section 5.4.4, p. 30); our own choice: The history is limited to data from 2016.
- Rule 3: found in the paper (Section 4.1, p. 10); our own choice: The cross-section is the current S&P 500 members.
- Rule 4: found in the paper (Section 5.4.4, p. 30)
- Rule 5: found in the paper (Section 4.1, p. 10); our own choice: Counting five years as 1260 daily returns and requiring a market value.
- Rule 6: found in the paper (Table 1 caption); our own choice: Applying the monthly strategy's decile cut to the daily sort.
- Rule 7: found in the paper (Section 5.4.4, p. 30); our own choice: The 100% size of each side follows the usual top-minus-bottom return.
- Rule 8: found in the paper (Section 5.4.4, p. 30); our own choice: The 100-stock minimum for holding positions.

## Notes from extraction to coding
- Target weekday: build the NYSE holiday calendar by rule inside the code, using only pandas, numpy and math. Holidays: New Year's Day (Monday if it falls on Sunday, not observed if on Saturday), MLK Day (3rd Monday of January), Washington's Birthday (3rd Monday of February), Good Friday (compute Easter), Memorial Day (last Monday of May), Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving (4th Thursday of November) and Christmas. Juneteenth, July 4 and Christmas move to Friday if on Saturday and to Monday if on Sunday. Then t is the second session after d. Do not use d's own weekday or d+1's.
- Returns: compute without forward-filling across missing prices. A stock needs a price on d to be ranked.
- Demeaning: take the cross-sectional mean row by row over the member columns passed on date d, then average per stock over rows with weekday w, skipping NaN.
- Eligibility: at least 1260 non-missing returns up to d. Ask for all history so far (capped at 20 years), with a warm-up of 1260 sessions, so that the backtest starts when the first stocks qualify (early 2021) and not with years of zero positions.
- Deciles: n = floor(eligible / 10) stocks in each leg. Break ties by ticker so the result is deterministic.
- Market value: use the accounts feed's market value as of d. Drop stocks where it is missing or not positive before ranking. No other accounting items are needed.
- Gross exposure is exactly 2. Apply no per-name cap.
- Every decision returns a full set of target weights (never 'no change'). Names not selected get zero.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review same-weekday-seasonality-keloharju-2016 --match yes` (or `--match no --note "..."`)
