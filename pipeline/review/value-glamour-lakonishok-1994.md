# Value Minus Glamour with Pure Style ETFs (`value-glamour-lakonishok-1994`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Contrarian Investment, Extrapolation, and Risk (Josef Lakonishok, Andrei Shleifer, Robert W. Vishny, 1994). https://doi.org/10.1111/j.1540-6261.1994.tb04772.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1994.tb04772.x`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/j.1540-6261.1994.tb04772.x)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's own sorts need accounting data, but its core claim, that cheap value stocks beat expensive glamour stocks, can be tested as a loose proxy with long-short value and growth style ETFs that have long price histories.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The weights are constant targets, returned on every month-end call, including the first. Handle a missing price pair by pair (RPV/RPG, RFV/RFG, RZV/RZG) so the book stays dollar-neutral. Gross exposure is exactly 2; make sure floating-point rounding of 1/3 does not push the sum of absolute weights above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review value-glamour-lakonishok-1994 --match yes` (or `--match no --note "..."`)
