# MACD Zero-Line Crossover on Italian and Canadian Equities, Ten-Day Holding (`macd-italy-canada-chong-2014`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Revisiting the Performance of MACD and RSI Oscillators (Terence Tai‐Leung Chong, Wing-Kam Ng, Venus Khim‐Sen Liew, 2014). https://doi.org/10.3390/jrfm7010001
- Found by: openalex (`doi:10.3390/jrfm7010001#macd-12-26-0-on-italian-and-canadian-equities`); text used: full text (https://www.mdpi.com/1911-8074/7/1/1/pdf?version=1393421986), read in memory
- One of several strategies in this paper: MACD(12,26,0) on Italian and Canadian equities: The paper's headline result: long for ten sessions after the 12/26-day MACD crosses above zero and short after it crosses below, ignoring signals in between, applied daily to the Milan Comit General and S&P/TSX Composite indices. A loose copy would use EWI and EWC, half the capital each, which track other indices and are priced in US dollars.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define the MACD(12,26,0) ten-day rule in full and report it for Italy and Canada, and it needs only daily closes. It is a trend signal on other markets than the library's Dow RSI reversal entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.01021, annual vol: None
- Where: Section 3.3 and footnote 7, p. 10: annual return of MACD(12,26,0) on the Milan Comit General alone, net of a 1% round-trip cost, 1976-2002. The paper gives 0.776% for the S&P/TSX Composite and no figure for the two combined. No Sharpe ratio is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.3, Transaction Cost); our own choice: The use of EWI and EWC and the equal 50/50 split.
- Rule 2: found in the paper (Section 2, Data and Methodology); our own choice: Starting the exponential averages at the first available close.
- Rule 3: found in the paper (Section 2, Rule 1); our own choice: Treatment of exact zero and the 26-observation warm-up.
- Rule 4: found in the paper (Section 2, end of methodology)
- Rule 5: found in the paper (Section 2, footnote 4); our own choice: The 50% slice size and zero weight outside the ten-day window.
- Rule 6: our own choice: Daily decision timing and leaving weights unchanged between signal starts and ends.

## Notes from extraction to coding
Keep the function stateless: on each call, rebuild each ETF's accepted-signal history by walking through all sessions from the start of the price series to the decision date, applying the ten-session lockout in order. Count sessions as rows of that ETF's non-missing closes. The EMA is pandas ewm(span=N, adjust=False). For each ETF, the state on session index i is +1 or -1 if the last accepted signal was at index s with i - s <= 9, otherwise 0 (at i - s = 10 the state is 0, and a crossing there is still ignored). Compare today's state vector with the previous session's state vector: if they are equal, return 'no change'; otherwise return weights of 0.5 times the state for both ETFs. On the first decision of the backtest, return the current target weights even if the state has not changed, if the engine allows detecting it (for example, no open positions while a state is non-zero may simply be left until the next change).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macd-italy-canada-chong-2014 --match yes` (or `--match no --note "..."`)
