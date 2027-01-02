# Hourly Moving-Average Slope Trend on 10-Year Treasuries (`tnote-hourly-slope-arnal-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Risks and Rewards of Trading Futures (Alexander F. Arnal, Ethan Andrew Patrick, 2015). https://digitalcommons.wpi.edu/mqp-all/1423
- Found by: openalex (`title:risks and rewards of trading futures#10-year-t-note-futures-slope-sign`); text used: full text (http://digital.wpi.edu/downloads/pn89d812k), read in memory, references and proofs removed (11,515 characters)
- One of several strategies in this paper: 10-year T-note futures slope sign: On hourly 10-year T-note futures bars, go long when a price slope crosses above zero and short when it crosses below, with stops, profit targets and extra exits. The slope's definition length and the exit levels are not reported.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state their own long/short rule on 10-year T-note futures (follow the sign of an hourly moving-average slope) and report its profit, and a 7-10 year Treasury ETF on hourly bars can carry it. The average's type and length and the exit levels are not reported, so it is a loose copy that differs from the S&P 500 pivot entry in both signal and market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: No annualised figure for this strategy. Table 9 (section 5.2.4) gives a Sharpe ratio of 0.04 from daily returns, 19 March to 12 August 2014, which is not annualised and sits beside a negative mean daily return, so it is not used.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, 10 Year T-note summary of strategy); our own choice: IEF as the instrument and regular trading hours only
- Rule 2: found in the paper (Section 3.3, Moving Averages); our own choice: Simple average, 10-bar length and the slope as the one-bar change of the average
- Rule 3: found in the paper (Section 4, 10 Year T-note summary of strategy); our own choice: Side taken at the first decision and no change at a zero slope
- Rule 4: found in the paper (Section 4, Chart Type and Timeframe); our own choice: The exact clock times of the decisions
- Rule 5: found in the paper (Section 5.1.4, Net profit during the trading period); our own choice: Sizing the single contract as 100% of NAV
- Rule 6: our own choice: Leaving out the stops, profit targets and extra exits, whose levels the paper does not report

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules fit a regression slope to raw closes with no moving average. Section 3.3 says all three strategies, including this one, build on a moving average. The signal should be the slope (bar-to-bar change) of a moving average of hourly closes, long when it crosses above zero and short below. Average type and length remain our choice. (the paper: "The common ground is the idea of a moving average.")

## Notes from extraction to coding
Use 60-minute bars and decision times 10:30, 11:30, 12:30, 13:30, 14:30, 15:30 and 'close'. Use only bars completed at the decision time, across sessions. The slope is SMA10(t) - SMA10(t-1), which needs 11 completed bars; until then hold nothing. It equals (close[t] - close[t-10]) / 10, so computing it that way avoids floating-point noise. On early-close days, use whatever bars are complete and skip decision times that do not occur. A slope of exactly zero (or an absolute value below 1e-12) returns no change. Return no change when the target side equals the current position, so there is no hourly rebalancing back to 100%. Positions are held overnight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tnote-hourly-slope-arnal-2015 --match yes` (or `--match no --note "..."`)
