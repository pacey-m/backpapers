# Lottery Anomaly Among Capital-Loss Stocks (MAX Long-Short) (`lottery-max-cgo-losers-an-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Lottery-Related Anomalies: The Role of Reference-Dependent Preferences (Li An, Huijun Wang, Wang Jian, Jianfeng Yu, 2019). https://doi.org/10.1287/mnsc.2018.3205
- Found by: openalex (`doi:10.1287/mnsc.2018.3205`); text used: full text (https://doi.org/10.24149/gwp259), read in memory, references and proofs removed (9,230 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms and reports a monthly double-sorted portfolio on capital gains overhang and last month's maximum daily return in US stocks. Both signals can be computed for point-in-time S&P 500 members from prices, volume and SEC-filed accounts.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, data description); our own choice: S&P 500 members instead of all stocks; use of the latest filed equity item; excluding stocks with missing equity.
- Rule 2: found in the paper (Appendix II, CGO_GH); our own choice: Calendar weeks, the last close as weekly price, and limiting turnover to 0-1.
- Rule 3: found in the paper (Section 2.1.1, Capital Gains Overhang); our own choice: 150 rather than the 200 weeks also mentioned in the appendix; using all available weeks below 260.
- Rule 4: found in the paper (Appendix II, CGO_GH)
- Rule 5: found in the paper (Section 2.1.2, Maxret)
- Rule 6: found in the paper (Section 2.3, Double Sorts); our own choice: Breakpoints from the S&P 500 eligible set.
- Rule 7: found in the paper (Section 2.3, Table 2 discussion); our own choice: Market value at formation as value weight; 100% of NAV per side; no position if a side is empty.
- Rule 8: found in the paper (Table 2 caption)

## Notes from extraction to coding
Warm-up: the minimum is 150 weeks of price and volume (about 750 sessions). Use up to 260 weeks when available, but do not require them. Stay in cash until enough stocks qualify.

Turnover: use market value on each past date if the engine supplies it as history (daily value traded / market value, summed over the week). If only the decision-date market value is available, derive current shares outstanding as market value / latest close and apply it to past split-adjusted volume (our choice). Do not divide split-adjusted volume by unadjusted filed share counts.

Weeks with missing price or volume get zero weight and do not count towards the 150. Treat their V as 0 in the survival product. Normalise the weights by their sum. Skip a stock if the sum is zero or P(t-1) is missing.

The decision week t is excluded entirely: n = 1 is the previous calendar week.

Book equity: take the 'equity' value with the latest period end among the filed quarterly and annual figures.

The two quintile sorts are independent, not conditional, and use the same eligible set. Use percentile ranks (rank / count) with cut-offs at 0.2 and 0.8. The corner portfolios may hold few names; do not cap or pad them.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lottery-max-cgo-losers-an-2019 --match yes` (or `--match no --note "..."`)
