# Price Momentum Decile Long-Short Portfolio (Quant Meltdown) (`momentum-12-1-decile-ls-sp500-khandani-2010`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: What happened to the quants in August 2007? Evidence from factors and transactions data (Amir E. Khandani, Andrew W. Lo, 2011). https://doi.org/10.1016/j.finmar.2010.07.005
- Found by: openalex (`doi:10.1016/j.finmar.2010.07.005#price-momentum-long-short-12-1`); text used: full text (https://www.nber.org/system/files/working_papers/w14465/w14465.pdf), read in memory, references and proofs removed (8,986 characters)
- One of several strategies in this paper: Price momentum long-short (12-1): Monthly, rank S&P 500 members on their 12-month return skipping the latest month. Go long the top decile and short the bottom decile, dollar neutral.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a monthly price-momentum long-short decile portfolio as one of its five factor portfolios, and it needs only stock prices. It can be built on point-in-time S&P 500 members in place of the S&P 1500.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, Factor Construction); our own choice: S&P 500 members instead of S&P 1500
- Rule 2: found in the paper (Section 4.1, item 4 (Price Momentum))
- Rule 3: found in the paper (Section 4.1, decile construction); our own choice: tie-breaking by ticker name
- Rule 4: found in the paper (Section 4.1, long/short portfolio construction)
- Rule 5: found in the paper (Section 4.1, end of section)

## Notes from extraction to coding
Take month-end prices as the last available session of each calendar month in the history, with the decision date as month-end t. The signal is P(t-1)/P(t-12) - 1, so 13 month-ends (t-12 through t) must be in the window. Rank only the columns supplied as members on the decision date, and do not forward-fill across missing month-end prices. If fewer than 10 stocks can be ranked, return zero weights. The sum of absolute weights is exactly 2, so guard against floating-point excess over the cap.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momentum-12-1-decile-ls-sp500-khandani-2010 --match yes` (or `--match no --note "..."`)
