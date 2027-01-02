# Bankruptcy-Risk Spread among S&P 500 Stocks Held at a Loss (O-Score) (`oscore-loss-overhang-an-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Lottery-Related Anomalies: The Role of Reference-Dependent Preferences (Li An, Huijun Wang, Wang Jian, Jianfeng Yu, 2019). https://doi.org/10.1287/mnsc.2018.3205
- Found by: openalex (`doi:10.1287/mnsc.2018.3205#bankruptcy-probability-spread-among-stocks-held-at-a-loss`); text used: full text (https://doi.org/10.24149/gwp259), read in memory, references and proofs removed (9,230 characters)
- One of several strategies in this paper: Bankruptcy-probability spread among stocks held at a loss: Each month, independently sort stocks into quintiles by capital gains overhang and by Ohlson O-score bankruptcy probability from filed accounts. Within the lowest overhang quintile, buy the lowest-probability quintile and short the highest, value-weighted, and hold for one month (Table 2).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors form and report this spread (O-score quintiles within the lowest capital-gains-overhang quintile, Table 2), and it can be built from S&P 500 prices, volume and filed accounts. Its signal is a slow accounting distress measure, distinct from the best-day-return entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, data description); our own choice: Using S&P 500 members as the universe and the current annual report for book equity.
- Rule 2: found in the paper (Table 1 caption); our own choice: Using the latest known share count where history is not available.
- Rule 3: found in the paper (Section 2.1.1 (Capital Gains Overhang))
- Rule 4: found in the paper (Appendix II, CGO definition); our own choice: Treating a partial week ending on the month-end as week t.
- Rule 5: found in the paper (Appendix II, Oscorep); our own choice: Leaving out the price-level deflator and using operating cash flow as funds from operations.
- Rule 6: found in the paper (Table 1 caption); our own choice: Which annual report is current, the 18-month staleness limit, the liabilities fallback and the handling of missing items.
- Rule 7: found in the paper (Section 2.3 (Double Sorts)); our own choice: Breakpoints over stocks having both signals.
- Rule 8: found in the paper (Section 2.3 (Double Sorts)); our own choice: Leg sizes of 100% of NAV and holding cash if a leg is empty.

## Notes from extraction to coding
- Use only filings dated before the decision date. Take the latest two fiscal years for NI and NIprev; if the previous year's net income is missing, the stock has no O-score.
- Compute assets, liabilities and other ratios in the same currency units. The natural log of assets can be taken in any unit, since it only shifts all scores equally.
- Volume from Yahoo is split-adjusted. If there is no share-count history, use shares = market value / close at the decision date and divide weekly split-adjusted volume by it. Clip weekly turnover to [0, 1].
- A week with missing price or volume gets zero weight, does not reduce the survival product, and does not count towards the 150 weeks.
- Group weeks by calendar week. The week containing the month-end is week t even if partial; its data do not enter the reference price or P(t-1).
- Form quintiles on ranks, with ties broken deterministically (for example rank(method='first') on tickers in sorted order).
- Before any stock has 150 weeks of history (about late 2018), hold cash and start the backtest from the first date with both legs filled.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review oscore-loss-overhang-an-2019 --match yes` (or `--match no --note "..."`)
