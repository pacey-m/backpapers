# Halloween Effect (Sell in May) across Country Stock Markets (`halloween-bouman-2002`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Halloween Indicator, “Sell in May and Go Away”: Another Puzzle (Sven Bouman, Ben Jacobsen, 2002). https://doi.org/10.1257/000282802762024683
- Found by: openalex (`doi:10.1257/000282802762024683`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule is a pure calendar signal (hold stocks November to April, stay out May to October), which can be tested directly with daily prices of country equity ETFs. It is out of the market about half the time.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only the month of the decision date: months {10, 11, 12, 1, 2, 3} mean invested, {4, 5, 6, 7, 8, 9} mean all zeros. An ETF counts as available if its close on the decision date is not NaN. The first decision follows the same rule, with no special handling and no lookback.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review halloween-bouman-2002 --match yes` (or `--match no --note "..."`)
