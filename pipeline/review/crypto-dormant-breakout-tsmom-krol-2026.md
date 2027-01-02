# Momentum plus Dormancy-Filtered Turtle Breakouts (Bitcoin and Ether) (`crypto-dormant-breakout-tsmom-krol-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Steretic Logic as a Risk Filter for Trend-Following Trading Systems: Gains over Classical Rules and Limits of the Theory (Oleksandr Krol, 2026). https://doi.org/10.5281/zenodo.24969583
- Found by: openalex (`doi:10.5281/zenodo.24969583#crypto-momentum-plus-dormancy-filtered-breakouts`); text used: full text (https://zenodo.org/records/24969584/files/sl_markets.pdf), read in memory, references and proofs removed (1,648 characters)
- One of several strategies in this paper: Crypto momentum plus dormancy-filtered breakouts: The same rules on BTC-USD and ETH-USD: 12-month time-series momentum, plus 55-day breakouts taken only when ATR20/ATR100 <= 0.8, with 2N stops, 20-day opposite-extreme exits and 1% risk per trade, decided daily on the 24/7 crypto calendar. This is the crypto leg of the paper's portfolio, which dominated its post-2018 results.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's dormancy-filtered momentum and breakout portfolio trades Bitcoin and Ether as two of its five instruments, so the authors do test these rules on both coins, although they never report the crypto part separately. It is built as its own entry because crypto cannot share a universe with the other instruments.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.03, annual return: 0.231, annual vol: None
- Where: Table 3 (also Table 1), M + TS portfolio, 2018–2026, all five instruments at 1% risk per trade, after costs. The paper reports no figure for Bitcoin and Ether alone.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract); our own choice: Trading only the two coins; execution at the next session's close
- Rule 2: found in the paper (Section 4, Strategies); our own choice: Monthly evaluation at month-end
- Rule 3: found in the paper (Section 4, Strategies); our own choice: The sizing formula 1% x price / 2N and holding it for the month
- Rule 4: found in the paper (Section 4, Strategies); our own choice: Simple averages and the standard true-range definition
- Rule 5: found in the paper (Section 4, Strategies); our own choice: Close-based trigger against highs and lows; both long and short
- Rule 6: found in the paper (Section 2); our own choice: Ratio measured on the day before the breakout
- Rule 7: found in the paper (Section 2); our own choice: Exact sizing formula, one unit, no pyramiding
- Rule 8: found in the paper (Section 4, Strategies); our own choice: Stop checked on daily closes; entry price is the fill close
- Rule 9: found in the paper (Section 4, Strategies); our own choice: Checked on closes; re-entry from the following day
- Rule 10: found in the paper (Section 4, Costs and accounting); our own choice: Adding the two books at full size, the gross cap of 2 and trading only on changes

## Notes from extraction to coding
Request all history so far (expanding window); about 400 calendar days is the minimum before the first BTC signals. Rebuild both books' states by replaying the rules day by day from the start of the available history on each call, so that the result is deterministic. Do not rely on the engine's entry date or price, because each net weight mixes two books.

Breakout signal on day t: the 55-day channel uses days t-55 to t-1, and the dormancy ratio uses true ranges ending at t-1 (it needs 100 true ranges). N for sizing and the stop is ATR20 ending at t. The target weight is set at t, the entry price is the close of t+1, and the stop is that price minus or plus 2N(t). Stop and channel exits can be evaluated from t+1 onwards.

Month-end means the last calendar day of the month. Compare that close with the close on the last day of the same month one year earlier. Do not treat an incomplete current month as a month-end.

ETH-USD begins 2017-11-09. Treat it as zero weight wherever a signal lacks history. The first ETH momentum signal is 2018-11-30.

The gross cap of 2 applies to the final summed weights only and does not change the stored per-book weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-dormant-breakout-tsmom-krol-2026 --match yes` (or `--match no --note "..."`)
