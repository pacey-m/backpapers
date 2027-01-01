# Lottery-Stock (MAX) Decile Spread (`trust-conditioned-max-bradrania-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Trust and lottery-related anomalies (Reza Bradrania, Ya Gao, 2026). https://doi.org/10.1016/j.iref.2026.106078
- Found by: openalex (`doi:10.1016/j.iref.2026.106078#unconditional-max-lottery-spread`); text used: full text (https://arxiv.org/pdf/2611.27020), read in memory, references and proofs removed (12,016 characters), cut to the first 200,000 of 255,958 characters
- One of several strategies in this paper: Unconditional MAX lottery spread: Each month, sort stocks by their largest daily return of the previous month, buy the lowest decile and short the highest, with no trust condition. The paper reports this for Nasdaq stocks, value- and equal-weighted; it can be tested equal-weighted on the point-in-time S&P 500 members.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Section 3 and Table 2 form monthly decile portfolios on the previous month's maximum daily return, plus the zero-cost spread between the extreme deciles, and report both equal- and value-weighted returns. The equal-weighted version needs only daily prices and can be run on point-in-time S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data and main variables; Table 2 caption); our own choice: S&P 500 members replace the paper's Nasdaq stocks
- Rule 2: found in the paper (Appendix: Variable Definitions, MAX)
- Rule 3: found in the paper (Section 3); our own choice: Tie-break by ticker
- Rule 4: found in the paper (Section 3); our own choice: Legs are mirrored (long low MAX, short high MAX); equal weighting is taken from the paper's two reported versions
- Rule 5: found in the paper (Table 2 caption)

## Notes from extraction to coding
Compute daily returns without forward-filling missing prices, and take the maximum over the available returns dated in the decision date's calendar month. Sort the eligible names by (MAX, ticker) and split them with numpy.array_split into 10 groups. The first group is long at +1/n each and the last is short at -1/n each, for a gross exposure of 2.0. Guard against floating-point sums slightly above 2. If fewer than 10 names are eligible, return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review trust-conditioned-max-bradrania-2026 --match yes` (or `--match no --note "..."`)
