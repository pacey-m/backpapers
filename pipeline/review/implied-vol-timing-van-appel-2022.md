# Equity Timing on Falling Option-Implied Volatility (`implied-vol-timing-van-appel-2022`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Determining safe retirement withdrawal rates using forward-looking distributions (Vaughan Van Appel, Eben Maré, 2022). https://doi.org/10.17159/sajs.2022/11933
- Found by: openalex (`doi:10.17159/sajs.2022/11933`); text used: open-access PDF (https://sajs.co.za/article/download/11933/18105), read in memory, references and proofs removed (6,601 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper times an equity index monthly on the change in option-implied moments. Its risk-neutral volatility signal can be closely approximated for the US market with the free ^VIX index, although the South African option data and the recovery-theorem real-world moments cannot be reproduced.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.4, annual return: 0.1485, annual vol: 0.1463
- Where: Table 1 (page 3), row 'RND': tactical allocation on risk-neutral volatility, FTSE/JSE Top 40, August 1996 to January 2018, including transaction costs. The return is the table's annualised mean. The Top 40 itself has a Sharpe ratio of 0.23 in the same table.

## Notes from extraction to coding
Find month-end VIX values as the last available ^VIX close within each calendar month of the history passed in. Compare the current month (the decision date) with the previous calendar month. A forward fill within the month is fine. On the first decision the previous month-end is available from the warm-up history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review implied-vol-timing-van-appel-2022 --match yes` (or `--match no --note "..."`)
