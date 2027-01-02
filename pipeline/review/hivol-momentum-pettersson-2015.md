# Momentum Among High-Volatility Stocks (`hivol-momentum-pettersson-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Essays on Momentum and Risk (John Pettersson, 2015). http://hdl.handle.net/10138/155628
- Found by: openalex (`title:essays on momentum and risk`); text used: full text (https://helda.helsinki.fi/server/api/core/bitstreams/f1f32888-d604-41a7-9b14-d319c20148c0/content), read in memory, references and proofs removed (10,860 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Essay 1 forms and tests a winners-minus-losers momentum portfolio among high-volatility US stocks, and the signal needs only prices, so it can be copied on S&P 500 members. The time-series momentum essay uses 26 international equity index futures, of which we have only a few US ones, so it is listed as a separate, looser entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Essay 1, Section 3 (Data)); our own choice: Restricting to S&P 500 members and requiring all month-end closes in the window.
- Rule 2: found in the paper (Essay 1, Section 3 (Data)); our own choice: Identifying REITs by SIC code 6798 and keeping stocks with no industry code.
- Rule 3: found in the paper (Essay 1, Section 3 (Data)); our own choice: Reading the window as 11 monthly returns.
- Rule 4: found in the paper (Essay 1, Section 2 (Preliminaries))
- Rule 5: found in the paper (Essay 1, Section 4.1)
- Rule 6: found in the paper (Essay 1, footnote 9 (equal weighting in Section 3)); our own choice: 100% of NAV on each side.
- Rule 7: found in the paper (Appendix A (Descriptive Statistics) of Essay 1)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules take every S&P 500 member. The paper keeps only CRSP share codes 10 and 11 (ordinary common stock), which excludes REITs, among others. The rule should drop REITs, identifiable by industry code (SIC 6798), before ranking. (the paper: "Only stocks with share codes 10 and 11 in CRSP are included.")

## Notes from extraction to coding
The universe is SP500_ACCOUNTS only to get the SIC industry code; no accounting items are used. Drop members whose SIC code equals 6798 (compare as an integer, and allow for a missing code, which keeps the stock). Do not drop SIC 60-69 as a whole: the paper does that only in its separate fair-value analysis. Month-end closes are the last session of each month in the daily frame; the decision date is the latest one. With C0 = current month-end, C1 = one month-end earlier and C12 = twelve month-ends earlier, the past return is C1/C12 - 1 and volatility is the std (ddof=1) of the 11 returns between C12 and C1. Require C0 through C12 to be non-missing for each member. Use a dependent sort: split into quintiles by past return (numpy.array_split on a stable sort, ties broken by ticker), then split each quintile into terciles by volatility. Only the top-volatility tercile of quintiles 1 and 5 is traded. Weights are +1/n_long and -1/n_short; make sure rounding does not push gross exposure above 2. Do not apply a price filter. If fewer than 30 stocks are eligible, hold nothing. At least 13 month-ends of history are needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hivol-momentum-pettersson-2015 --match yes` (or `--match no --note "..."`)
