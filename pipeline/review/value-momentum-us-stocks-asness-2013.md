# Value and Momentum Everywhere: US Stock Value-Momentum Combination (`value-momentum-us-stocks-asness-2013`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Value and Momentum Everywhere (Clifford S. Asness, Tobias J. Moskowitz, Lasse Heje Pedersen, 2013). https://doi.org/10.1111/jofi.12021
- Found by: openalex (`doi:10.1111/jofi.12021#s-p-500-stock-value-momentum-blend`); text used: full text (https://research-api.cbs.dk/ws/files/44523827/lasse_heje_pedersen_value_and_momentum_postprint.pdf), read in memory, references and proofs removed (11,840 characters)
- One of several strategies in this paper: S&P 500 stock value-momentum blend: Monthly long-short on S&P 500 members: 50/50 rank blend of 12-1 momentum and long-term reversal (about 650 sessions back to 126 back), top decile long and bottom decile short, dollar-neutral.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests a 50/50 value and momentum combination on individual US stocks, with value measured as book-to-market and momentum as MOM2-12. Both signals can be built from S&P 500 members and their filed accounts. This replaces the long-term-reversal value proxy guessed from the abstract with the authors' own definition.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.86, annual return: 0.058, annual vol: 0.068
- Where: Table I, Panel A, U.S. stocks (01/1972-07/2011), 50-50 Combination, 'Factor' column (rank-weighted long-short). Annualised, gross of trading costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section I.A, Data, Global Individual Stocks); our own choice: Identifying financials and REITs by SIC codes 6000-6999, and using S&P 500 members as the universe.
- Rule 2: found in the paper (Section I.B, Value and Momentum Measures); our own choice: The 18-month age limit, the components of book equity and the exclusion of zero or negative book equity.
- Rule 3: found in the paper (Section I.B, Value and Momentum Measures)
- Rule 4: found in the paper (Section I.B, Value and Momentum Measures)
- Rule 5: found in the paper (Section I.D, Value and Momentum Factors, equation (1)); our own choice: Average ranks for ties.
- Rule 6: found in the paper (Section I.D, equation (3))
- Rule 7: found in the paper (Section V, Robustness and Implementation, Transaction costs)

## Notes from extraction to coding
Pool the quarterly and annual records and pick the one with the latest period end that satisfies the 6 to 18 month window; the fourth quarter may appear only in the annual record. Measure the 6 and 18 months as calendar offsets from the decision date (period_end <= date - DateOffset(months=6)). Month-end prices are the last available close in each calendar month of the daily panel, so 13 month-ends are needed (t-12 through t). The stock also needs a valid close on the decision date. If a company has two share classes in the index, treat each ticker as its own security, and make sure the market value used for book-to-market is the whole company's and not one class's, if the data allows. If fewer than about 20 stocks are eligible, hold nothing. Do not renormalise after averaging the two portfolios. Guard against floating-point drift so that gross exposure never exceeds 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review value-momentum-us-stocks-asness-2013 --match yes` (or `--match no --note "..."`)
