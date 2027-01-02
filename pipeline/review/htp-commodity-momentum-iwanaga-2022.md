# High-to-Price Commodity Futures Momentum (`htp-commodity-momentum-iwanaga-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Commodity momentum decomposition (Yasuhiro Iwanaga, Ryuta Sakemoto, 2022). https://doi.org/10.1002/fut.22382
- Found by: openalex (`doi:10.1002/fut.22382`); text used: full text (https://ousar.lib.okayama-u.ac.jp/files/public/6/63990/20241002090955626670/fulltext20221017-5.pdf), read in memory, references and proofs removed (11,607 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors form a monthly long-short tercile portfolio of commodity futures on a high-to-price (HTP) signal and report its performance. The signal needs only futures prices, and 21 of their 27 markets are available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.56, annual return: 0.0969, annual vol: 0.1716
- Where: Table 1, HTP column: equal-weighted tercile long-short portfolio of 27 commodity futures, January 1986 to December 2021, before trading costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data); our own choice: Restricting to the 21 markets available to us.
- Rule 2: found in the paper (Section 2, Data)
- Rule 3: found in the paper (Section 3, Methodology, Equation (4); Table 1 notes); our own choice: The high is taken over month-end prices rather than daily prices.
- Rule 4: found in the paper (Section 3, Methodology); our own choice: Rounding of the tercile size with floor(N/3).
- Rule 5: found in the paper (Section 3, Methodology); our own choice: Handling of tied signal values.
- Rule 6: found in the paper (Section 3, Methodology); our own choice: Holding nothing when fewer than 3 markets are eligible.

## Notes from extraction to coding
A month-end price is the last available price in that calendar month on the roll-adjusted front series (e.g. CL=F). With m as the decision month, the window is the month-ends m-11 through m-1 inclusive (11 prices); do not include month m in the high or anywhere in the signal. Eligibility: all 11 month-end prices exist and the market has a price in month m. HTP is exactly 0 when the first price of the window is the highest, so ties at the bottom are common and must be handled as in rule 5. To do this, sort by the signal and, for the group of equal values straddling the k-th place, split the remaining slots (each worth 1/k) equally among all members of the group. Do the same from the bottom for the short leg, then add the long and short weights per market. Treat values within 1e-12 as tied. Return weights only on month-end decision dates.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review htp-commodity-momentum-iwanaga-2022 --match yes` (or `--match no --note "..."`)
