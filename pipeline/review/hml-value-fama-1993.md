# Value Minus Growth Factor (HML) with Style ETFs (`hml-value-fama-1993`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Common risk factors in the returns on stocks and bonds (Eugene F. Fama, Kenneth R. French, 1993). https://doi.org/10.1016/0304-405x(93)90023-5
- Found by: openalex (`doi:10.1016/0304-405x(93)90023-5`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's value factor (HML) can be traded as a long-short spread between liquid value and growth style ETFs across large and small caps. It is a loose proxy, since the original sorts individual stocks on accounting book-to-market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Constant target weights, returned on every monthly decision date including the first. No lookback is needed. If any of the four prices is missing on the decision date, return no change (or zero weights if no position has been opened).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hml-value-fama-1993 --match yes` (or `--match no --note "..."`)
