# Treasury Duration Timing on the 3-Month Trend in the 10-Year Yield (`treasury-trend-duration-yu-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Treasury Macro Lab: What drove Treasury losses, and which hedges helped? (Yu, 2026). https://doi.org/10.6084/m9.figshare.35528314.v1
- Found by: openalex (`doi:10.6084/m9.figshare.35528314.v1`); text used: full text (https://figshare.com/articles/preprint/Untitled_Item/35528314/1/files/73180396.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests several Treasury duration strategies, and its trend book (A) needs only the 10-year yield and Treasury prices, so it can be built in full with Treasury ETFs. The headline curve strategy (C) and the macro and combined books depend on Philadelphia Fed survey forecasts, which we do not have.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.96, annual return: -0.0593, annual vol: None
- Where: Table 'Evaluation window, 2022–2025' (p. 1), row 'A Trend': Sharpe -0.96 and CAGR -5.93%, net of financing and 1 bp trading costs, using synthetic zero-coupon Treasuries.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Portfolio design and data, Allocation, p. 3); our own choice: The ^TNX index as the source of the 10-year yield; the paper uses GSW zero yields.
- Rule 2: found in the paper (Portfolio design and data, Allocation, p. 3)
- Rule 3: found in the paper (Portfolio design and data, Allocation, p. 3)
- Rule 4: found in the paper (Portfolio design and data, Pricing, p. 3)
- Rule 5: found in the paper (Portfolio design and data, Pricing, p. 3); our own choice: Use of Treasury ETFs and their assumed durations of 1.9, 4.4 and 7.2 years.
- Rule 6: found in the paper (Portfolio design and data, Information set, p. 3)

## Notes from extraction to coding
Drop NaN values of ^TNX before taking the 63-observation difference (it needs 64 valid values); use the latest valid value at or before the decision date. Treat an absolute change below 1e-9 as zero. If there is not enough history, return all-zero weights. The ^TNX weight is always 0. Compute the ETF weights from the formula rather than the rounded figures. Gross exposure stays below the cap of 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review treasury-trend-duration-yu-2026 --match yes` (or `--match no --note "..."`)
