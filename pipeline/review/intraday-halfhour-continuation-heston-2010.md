# Intraday Half-Hour Reversal Across Sector and Industry ETFs (`intraday-halfhour-continuation-heston-2010`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Intraday Patterns in the Cross‐section of Stock Returns (Steven L. Heston, Robert A. Korajczyk, Ronnie Sadka, 2010). https://doi.org/10.1111/j.1540-6261.2010.01573.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2010.01573.x#intraday-nondaily-half-hour-reversal`); text used: full text (https://arxiv.org/pdf/1005.3535), read in memory, references and proofs removed (9,890 characters)
- One of several strategies in this paper: Intraday nondaily half-hour reversal: Each half-hour, rank the same US sector and industry ETFs on their average half-hour return over the previous 12 intervals (lags 1-12, excluding the same-time lag 13). Buy the lowest decile, short the highest and hold for one half-hour (intraday).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines this strategy itself: decile portfolios sorted on the average return over half-hour lags 1-12 and held for one half-hour, where losers beat winners. It can be tested on 1-minute data using sector and industry ETFs as proxies for individual NYSE stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section I.A, Methodology); our own choice: The whole ETF list replaces the paper's NYSE common stocks.
- Rule 2: found in the paper (Section I.A, Methodology)
- Rule 3: found in the paper (Section I.C, Patterns Across Past-Return Deciles)
- Rule 4: found in the paper (Section I.C, Table III discussion); our own choice: The 100% per leg sizing and the ETF decile size of 3.
- Rule 5: found in the paper (Section I.C)
- Rule 6: found in the paper (Section I.A, Methodology); our own choice: Decision times, one-minute fill delay, closing at the end of the day and filling the first interval at the open.

## Notes from extraction to coding
Use 30-minute bars. Decision times: "10:00", "10:30", ..., "15:30", "close-1", "close".
- At close-1, return all zeros (the order fills at the close).
- At close, the last bar of the day is complete. The order fills at the next open.
- On early-close days, scheduled times after the early close should do nothing. Close-1 and close still apply relative to the actual close.
- Interval return for the first bar of a session is close/open - 1 of that bar. For later bars it is close/previous bar's close - 1 within the same session. Never span the overnight gap.
- Average over the available returns among the last 12 intervals. Exclude an ETF with fewer than 10 of them (our choice).
- Decile size is max(1, round(0.1 * number of eligible ETFs)), which is 3 for 30.
- Break ties by ticker name.
- If fewer than 12 completed intervals exist, or fewer than 20 ETFs are eligible, return all zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review intraday-halfhour-continuation-heston-2010 --match yes` (or `--match no --note "..."`)
