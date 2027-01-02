# Momentum with a 10%/20% Buy/Hold Spread (`momentum-buy-hold-novy-marx-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A Taxonomy of Anomalies and Their Trading Costs (Robert Novy‐Marx, Mihail Velikov, 2016). https://doi.org/10.1093/rfs/hhv063
- Found by: openalex (`doi:10.1093/rfs/hhv063`); text used: full text (https://www.nber.org/papers/w20721.pdf), read in memory, references and proofs removed (4,460 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule stays as momentum with the 10%/20% buy/hold spread. The paper does call ValMomProf the clear winner of Table 8, but that ranks results and does not name a main strategy. Momentum is the case the authors work through in detail for the spread (Figure 5) and build into their own sS momentum factor, and it is the strategy this library entry describes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Appendix A.1, Anomaly Construction); our own choice: S&P 500 members instead of all NYSE, AMEX and Nasdaq stocks; market value must be positive
- Rule 2: found in the paper (Appendix A.1.2, Momentum)
- Rule 3: found in the paper (Table 2 caption and Appendix A.1); our own choice: breakpoints computed over eligible S&P 500 members instead of NYSE stocks
- Rule 4: found in the paper (Section 5.3)
- Rule 5: found in the paper (Section 5.3); our own choice: closing a position when the stock stops being an eligible member
- Rule 6: found in the paper (Appendix A.1, Anomaly Construction); our own choice: each side scaled to 100% of NAV, the standard reading of a self-financing spread
- Rule 7: found in the paper (Appendix A.1.2, Momentum; Table 2); our own choice: decision on the last session of the month

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade plain momentum. The authors' headline 10%/20% result is ValMomProf (net 1.02% monthly, t=6.19, versus momentum's 0.85%), computable from S&P 500 accounts. Rank on summed book-to-market, gross profitability (GP/assets) and momentum ranks; keep the monthly, value-weighted 10%/20% rule. (the paper: "The clear winner is the ValMomProf")

## Notes from extraction to coding
Month-end closes come from the price history up to the decision date; t-1 is the previous month's last session and t-12 is twelve month-ends back. Require both prices to be present, and a current price at t. Determine which names are already held long or short from the current positions (sign of the held weight). A name held long that now ranks in the bottom 10% is closed as a long and opened as a short, and the reverse for shorts. Define the top 10% as percentile rank above 0.90 and the top 20% as above 0.80, with the bottom groups symmetric; break ties by ticker so the result is deterministic. Members with a missing or non-positive market value are excluded from both ranking and holding. If a company has two share classes in the index, check that the market value is not counted twice if the data allow it. Return target weights for all held names every month, not 'no change'.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momentum-buy-hold-novy-marx-2016 --match yes` (or `--match no --note "..."`)
