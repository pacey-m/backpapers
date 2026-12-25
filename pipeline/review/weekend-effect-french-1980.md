# Weekend Effect: Short US Stocks from Friday's Close to Monday's Close (`weekend-effect-french-1980`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Stock returns and the weekend effect (Kenneth R. French, 1980). https://doi.org/10.1016/0304-405x(80)90021-5
- Found by: openalex (`doi:10.1016/0304-405x(80)90021-5`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The weekend effect is a pure calendar rule on a broad US stock index, so daily SPY closes are enough to test it. Only the metadata was available, so the rule follows the paper's widely documented finding and the details are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the holidays for the years of t, s and u, including the year boundary. Compute Good Friday as Easter Sunday minus 2 days, using the anonymous Gregorian computus with integer arithmetic. A 1 January that falls on Saturday gives no holiday on 31 December. Compare weeks with (ISO year, ISO week). Return an explicit target (-1.0 or 0) on every date, not 'no change'. Do not infer the next session from the price index, which ends at t. The first decision needs no price history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekend-effect-french-1980 --match yes` (or `--match no --note "..."`)
