# 50-Day Moving Average Rule on US Size Segments (`moving-average-size-marshall-2017`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Time series momentum and moving average trading rules (Ben R. Marshall, Nhut H. Nguyen, Nuttawat Visaltanachoti, 2017). https://doi.org/10.1080/14697688.2016.1205209
- Found by: openalex (`doi:10.1080/14697688.2016.1205209`); text used: full text (https://figshare.com/articles/journal_contribution/Time_series_momentum_and_moving_average_trading_rules/29026703/1/files/54424703.pdf), read in memory, references and proofs removed (5,334 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a daily moving-average rule that holds equities on a buy signal and Treasury bills otherwise, with US size-quintile portfolios as its base test. ETFs can stand in for the quintiles and the T-bill.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.99, annual return: 0.174, annual vol: 0.125
- Where: 50-day long-only MA rule on the middle size quintile (Q3), 1963-2013, before costs: Table 1, Panel E (Sharpe) and Panel C (raw mean return); Table 5, row MA3 - RF (standard deviation of excess returns). The paper reports no combined five-quintile portfolio. Table 1, Panel E gives Sharpe ratios for quintiles 1 to 5 of 1.27, 1.07, 0.99, 0.90 and 0.44.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Trading Rules and Data); our own choice: The ETF chosen to stand for each size quintile.
- Rule 2: our own choice: Equal 20% slices across the five size portfolios.
- Rule 3: found in the paper (Section 3.3, footnote 10); our own choice: Using 50 days as the single look-back among the four tested.
- Rule 4: found in the paper (Section 2, equations 2a-2b)
- Rule 5: found in the paper (Section 2, after equation 2b); our own choice: BIL as the risk-free asset; the expected share of time out is our reading of the day counts in Table 2.
- Rule 6: found in the paper (Section 2, after equation 2b)

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules add ten country ETFs, giving them two thirds of capital. The paper's base strategy is the five US size quintiles; international markets are only an additional robustness test (Section 4.2). Drop the country sleeves and give each US size ETF 1/5 of NAV. (the paper: "We use value-weighted size quintile portfolios from Ken French’s website")
- Rules leave a slice without a buy signal in cash earning nothing. The paper invests it in Treasury bills (Section 2), and this is part of its reported returns. Hold each inactive slice in a T-bill ETF such as BIL or SHV. (the paper: "invest in the risk-free asset at times when there is no buy signal")

## Notes from extraction to coding
BIL is traded but gets no moving-average signal. Its weight is 0.2 times the number of equity ETFs without a buy signal, so the weights always sum to 1. An equity ETF with fewer than 50 valid closes counts as having no buy signal. The average uses the 50 most recent closes including the decision day. Equality with the average counts as no buy signal. On the first decision, set all weights from the current signals. Afterwards, return 'no change' if no equity ETF's signal differs from the previous session's; otherwise return the full target vector. Never renormalise the equity slices across the ETFs that have a signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review moving-average-size-marshall-2017 --match yes` (or `--match no --note "..."`)
