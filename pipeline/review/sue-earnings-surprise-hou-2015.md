# Earnings Surprise (SUE) Decile Long-Short (`sue-earnings-surprise-hou-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Digesting Anomalies: An Investment Approach (Kewei Hou, Chen Xue, Lu Zhang, 2015). https://doi.org/10.1093/rfs/hhu068
- Found by: openalex (`doi:10.1093/rfs/hhu068#earnings-surprise-sue-decile-spread`); text used: full text (https://www.nber.org/papers/w18435.pdf), read in memory, references and proofs removed (8,924 characters)
- One of several strategies in this paper: Earnings Surprise (SUE) Decile Spread: Each month, buy the top and short the bottom value-weighted decile of US stocks by standardized unexpected earnings: the latest quarterly EPS change from four quarters earlier, divided by the standard deviation of that change over the prior eight quarters (at least six). Portfolios are held one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms value-weighted SUE deciles each month and reports the high-minus-low return. The signal can be built from S&P 500 members' filed quarterly accounts, and it differs from the momentum and q-factor entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, sample description); our own choice: S&P 500 members as the starting universe, the fallback for book equity items, and keeping firms with a missing SIC code or book equity
- Rule 2: found in the paper (Section 3.1, Post-earnings-announcement Drift); our own choice: the income and share-count items used for earnings per share and the inferred split adjustment
- Rule 3: found in the paper (Section 3.1, Post-earnings-announcement Drift); our own choice: sample standard deviation and the six-month staleness limit
- Rule 4: found in the paper (Section 3.1, Post-earnings-announcement Drift); our own choice: breakpoints from eligible S&P 500 members instead of NYSE stocks
- Rule 5: found in the paper (Section 3.1, Post-earnings-announcement Drift)
- Rule 6: found in the paper (Section 3.1, discussion of Table 2); our own choice: 100% of NAV on each side

## Notes from extraction to coding
Order the quarters by period end. Match 'four quarters earlier' by period end about one year before (365 days, tolerance about 45 days), not by list position alone, because quarters can be missing. The eight prior changes are those of the eight fiscal quarters immediately before the latest one. This needs up to 13 quarters, which is the maximum supplied. A missing quarter only removes the changes that depend on it.

Treat a non-positive share count as missing; fourth-quarter figures derived from annual reports can be odd. Fill a missing share count from the nearest older quarter that has one (else the nearest newer one) only for a quarter that has earnings. Do the split detection on consecutive available share counts before dividing.

Take book equity from the latest filed quarter.

Sort ascending and break ties deterministically (for example by ticker). Decile size follows from the rank, for example floor(rank*10/N). If fewer than 50 firms have a signal, hold nothing.

Skip members with no price on the decision date or no positive market value. If two share classes of one company are both members, keep them as separate columns, but make sure the company's market value is not counted twice if the data give the whole company value to each.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sue-earnings-surprise-hou-2015 --match yes` (or `--match no --note "..."`)
