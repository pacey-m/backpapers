# Same-Session Reversal in Commodity ETFs (`commodity-etf-session-reversal-wu-2026`)

- Outcome: **failed** on 2026-12-29 (AI-generated, unverified)
- Paper: Overnight and Daytime Returns in Commodity ETFs: Do Session Anomalies Survive Trading Costs and Multiple Testing? (Zhefan Wu, Eugene Pinsky, 2026). https://doi.org/10.3390/commodities5040026
- Found by: openalex (`doi:10.3390/commodities5040026#session-reversal-in-commodity-etfs`); text used: full text (https://www.mdpi.com/2813-2432/5/4/26/pdf), read in memory, references and proofs removed (12,500 characters)
- One of several strategies in this paper: Session reversal in commodity ETFs: On the same nine commodity ETFs, each ETF takes a position in the next session (overnight or daytime) opposite to the sign of its return over the previous session: long after a down session, short after an up session. Trades at the open and the close, intraday.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a Reversal rule for each session and tests it in both (Reversal/Reversal) on nine liquid commodity ETFs. It needs only session open and close prices, which the intraday engine supplies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1)
- Rule 2: found in the paper (Section 3.2)
- Rule 3: found in the paper (Section 4.1, below Equation (8)); our own choice: Placing the order one minute before the close so that it fills at the close.
- Rule 4: found in the paper (Section 4.1, below Equation (8)); our own choice: Computing the signal at the previous close so that the order fills at the open.
- Rule 5: found in the paper (Section 4.1); our own choice: Treating a missing price the same way as a zero return.
- Rule 6: our own choice: Equal one-ninth slices combining the nine ETFs into one portfolio.

## Notes from extraction to coding
Use two decision times: "close-1" and "close".
- At "close-1" on day t, return weights of -sign(O_t / C_{t-1} - 1) / 9. This order fills at the close of day t.
- At "close" on day t, return weights of -sign(C_t / O_t - 1) / 9. This order fills at the open of day t+1.
- O_t is the open of the first regular-hours bar of day t. C_t is the last regular-hours price of day t.
- Signals always use the session's own prices, never fill prices.
- Both calls must return explicit weights for all nine ETFs, not 'no change', so that targets are restored at every boundary.
- C_{t-1} to O_t must be on a comparable basis. Adjust for splits (USO had a 1-for-8 reverse split in April 2020) and for ex-distribution dates if the bars are not already adjusted.
- Thinly traded funds (DBP, DBE, DBB) may lack minute bars near the open or close. Use the first or last available regular-hours trade of that day. If a day has no bar at all, give that ETF weight 0.
- Early-close days use that day's actual close.
- On the first day, any signal without a previous close gets weight 0.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: no intraday data could be downloaded for ['DBP'] (check the tickers on Alpaca)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-etf-session-reversal-wu-2026 --match yes` (or `--match no --note "..."`)
