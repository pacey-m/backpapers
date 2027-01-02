# Six-Month Momentum Deciles with Six-Month Overlapping Holding (`momentum-6m-deciles-hou-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Digesting Anomalies: An Investment Approach (Kewei Hou, Chen Xue, Lu Zhang, 2015). https://doi.org/10.1093/rfs/hhu068
- Found by: openalex (`doi:10.1093/rfs/hhu068#six-month-momentum-deciles`); text used: full text (https://www.nber.org/papers/w18435.pdf), read in memory, references and proofs removed (8,924 characters), cut to the first 200,000 of 251,253 characters
- One of several strategies in this paper: Six-month momentum deciles: Each month, sort stocks into deciles on the return from month t-7 to t-2 (skipping t-1), long winners and short losers, value-weighted, with six-month holding and overlapping portfolios.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms six-month momentum deciles with a skipped month and six-month overlapping holding, and reports the winner-minus-loser return (Appendix C.1, with the overlapping mechanics in Section 3.2). It can be copied on S&P 500 members with value weights from market values.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, p. 4); our own choice: SIC range 6000-6999; keeping stocks whose book equity cannot be computed
- Rule 2: found in the paper (Appendix C.1)
- Rule 3: found in the paper (Appendix C.1); our own choice: breakpoints from eligible S&P 500 members instead of NYSE stocks
- Rule 4: found in the paper (Appendix C.1); our own choice: leaving out stocks with no market value
- Rule 5: found in the paper (Section 3.2, Size and Momentum); our own choice: rebuilding earlier selections from current members and eligibility
- Rule 6: found in the paper (Appendix C.1)

## Notes from extraction to coding
Take month-end closes from the price window (last session of each calendar month). Thirteen month-ends are needed for all six sub-portfolios (k=5 uses P(6) and P(12)). Until then, average only over the sub-portfolios that can be formed, dividing by their number. Use pandas rank or quantile cuts with a deterministic tie-break by ticker. Each sub-portfolio is ranked separately, over the stocks with valid prices for its own signal. Do not forward-fill a missing month-end price to create a signal. Net the long and short weights per stock across sub-portfolios.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momentum-6m-deciles-hou-2015 --match yes` (or `--match no --note "..."`)
