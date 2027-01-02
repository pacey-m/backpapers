# Capital Gains Overhang Spread in S&P 500 Stocks (`cgo-spread-an-2020`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Lottery-Related Anomalies: The Role of Reference-Dependent Preferences (Li An, Huijun Wang, Wang Jian, Jianfeng Yu, 2020). https://doi.org/10.1287/mnsc.2018.3205
- Found by: openalex (`doi:10.1287/mnsc.2018.3205#capital-gains-overhang-spread`); text used: full text (https://doi.org/10.24149/gwp259), read in memory, references and proofs removed (9,230 characters)
- One of several strategies in this paper: Capital gains overhang spread: Each month, sort stocks into quintiles by the Grinblatt-Han capital gains overhang; buy the highest quintile and short the lowest, value-weighted, and hold for one month (Table 1, Panel A).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms value-weighted quintile portfolios on capital gains overhang, holds them for a month and reports the top-minus-bottom return (Table 1, Panel A). The signal needs only prices, volume and shares outstanding, and it differs from the lottery (MAX) entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 1 caption); our own choice: Book equity definition and use of the latest filed annual report; restriction to S&P 500 members.
- Rule 2: found in the paper (Table 1 caption); our own choice: Shares implied by market value, calendar-week construction and the 0 to 1 cap.
- Rule 3: found in the paper (Table 1 caption; Appendix II, CGOGH); our own choice: Treating the calendar week of the month-end as week t.
- Rule 4: found in the paper (Section 2.1.1); our own choice: Treatment of missing weeks.
- Rule 5: found in the paper (Table 1 caption)
- Rule 6: found in the paper (Table 1 caption); our own choice: Breakpoints taken over eligible S&P 500 members.
- Rule 7: found in the paper (Section 2.2); our own choice: 100% of NAV per leg and market value at the decision date as weights.
- Rule 8: found in the paper (Table 1 caption); our own choice: Cash before enough history exists.

## Notes from extraction to coding
Compute turnover from share volume on the same split-adjusted basis as the shares outstanding (market value / unadjusted-for-dividends price, if the engine offers it). If the engine supplies a daily history of market value or shares, divide each day's volume by the shares of that day and sum over the week. Otherwise use the shares implied on the decision date for all weeks.

The reference price recursion can be vectorised: walk back from week t-1, keeping a running survival product of (1 - V). Each week's raw weight is V times the product accumulated from more recent weeks, and the product is updated afterwards. Missing weeks contribute V = 0 and no price.

The 260-week window is truncated to whatever history exists, subject to the 150-week minimum. Do not require the full 260 weeks before starting. Set the warm-up to about 150 weeks (roughly 755 sessions).

Quintiles: rank CGO with ties broken by ticker order, with the top and bottom groups each holding floor(N/5) names. If there are two share classes of one company, treat each ticker as its own stock.

The publication year is set to 2020 (journal issue); the online-first date was 2019.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review cgo-spread-an-2020 --match yes` (or `--match no --note "..."`)
