# Levy Relative Strength Rule with a Cast-Out Rank, Market-Hedged (`relstrength-jensen-1970`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: RANDOM WALKS AND TECHNICAL THEORIES: SOME ADDITIONAL EVIDENCE (Michael C. Jensen, George A. Benington, 1970). https://doi.org/10.1111/j.1540-6261.1970.tb00671.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1970.tb00671.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests Levy's relative strength stock-selection rule, which needs only weekly closing prices and can be run on point-in-time S&P 500 members. Only the citation was available, so the parameters come from the widely documented version of the rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Current holdings are the SP500 names with a non-zero current position; exclude SPY from the holdings set and from the ranking. Build weekly closes by taking the last available session of each calendar week in the history, up to the decision date. A stock needs non-NaN values in all 27 of those weekly closes. Break ties in the ratio by ticker name so the result is deterministic. Use a sell condition of rank > 0.8*M with rank 1 = highest. Sells are applied first, then the vacancies are filled. Return the full target weights every week, and make sure floating-point rounding does not push the sum of absolute weights above 2 (for example scale both sides by 0.9999).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review relstrength-jensen-1970 --match yes` (or `--match no --note "..."`)
