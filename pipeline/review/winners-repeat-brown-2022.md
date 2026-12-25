# One-Month Trend Across Asset Classes (Winners Repeat, Losers Repeat) (`winners-repeat-brown-2022`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Winners Repeat, Losers Repeat (Rob Brown, 2022). https://doi.org/10.3905/joi.2022.1.226
- Found by: openalex (`doi:10.3905/joi.2022.1.226`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a simple month-to-month trend rule across domestic and international stocks, bonds, commodities and currencies, which liquid ETFs can test. The exact rule is not given in the abstract, so we assume a one-month time-series momentum rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end prices by taking the last available close in each calendar month from the history up to the decision date; the decision date is the current month-end. Compute each ETF's signal independently. On the first decision the warm-up history already contains the previous month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review winners-repeat-brown-2022 --match yes` (or `--match no --note "..."`)
