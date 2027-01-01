# Overconfidence-Driven Momentum Long-Short on S&P 500 Stocks (`overconfidence-momentum-ls-daniel-2015`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Overconfident Investors, Predictable Returns, and Excessive Trading (Kent Daniel, David A. Hirshleifer, 2015). https://doi.org/10.1257/jep.29.4.61
- Found by: openalex (`doi:10.1257/jep.29.4.61`); text used: full text (https://www.nber.org/papers/w21945.pdf), read in memory, references and proofs removed (14,795 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is mainly a review of overconfidence models, but it defines a price momentum long-short portfolio (buy past risers, short past fallers) and links it to its dynamic overconfidence model. That portfolio can be built from S&P 500 daily closes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.2, price momentum paragraph); our own choice: Restricting to S&P 500 members and the price-availability requirement
- Rule 2: found in the paper (Section 2.3, description of the UMD portfolio); our own choice: Skipping the most recent month
- Rule 3: found in the paper (Section 2.3, description of the UMD portfolio); our own choice: Leaving out stocks with a return of exactly zero
- Rule 4: found in the paper (Section 2.3, description of the SMB zero-investment portfolio); our own choice: Equal weighting; applying the $1 long and $1 short sizing, stated for SMB, to UMD; holding nothing if a side is empty
- Rule 5: found in the paper (Section 2.3, description of the SMB portfolio); our own choice: Applying monthly re-formation without overlapping holdings to the momentum portfolio

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules buy the top 30% and short the bottom 30% by rank. The paper's momentum portfolio (UMD definition, section 2.3) splits by sign. Buy every eligible stock whose past-period return is positive and short every one whose return is negative, instead of using rank cutoffs. (the paper: "buying stocks that rose in price in the previous time period")

## Notes from extraction to coding
Take month-end closes as the last session of each calendar month in the price window. With the decision at month-end t, signal = P[t-1] / P[t-12] - 1, which needs 13 month-end observations including the current one. Only use current members (the columns given on the decision date) with non-NaN prices at t, t-1 and t-12. Winners: signal > 0, each weighted 1/n_winners. Losers: signal < 0, each weighted -1/n_losers. Do not rank or apply percentile cutoffs, and do not cap individual weights. If either side is empty, or fewer than 100 stocks are eligible (a data-quality guard), hold nothing. Make sure floating-point rounding does not push the sum of absolute weights above 2 (for example scale by 0.999999).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review overconfidence-momentum-ls-daniel-2015 --match yes` (or `--match no --note "..."`)
