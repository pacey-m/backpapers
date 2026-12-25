# Six-Month Price Momentum, Winners minus Losers (`momentum-chan-1996`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Momentum Strategies (Louis K.C. Chan, Narasimhan Jegadeesh, Josef Lakonishok, 1996). https://doi.org/10.1111/j.1540-6261.1996.tb05222.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1996.tb05222.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's price-momentum effect (buying six-month winners and selling six-month losers) needs only daily prices and can be tested on S&P 500 members. Its earnings-surprise, announcement-return and analyst-revision signals need data that is not available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end prices as the last available close in each calendar month of the history passed in; the decision date is the month-end of month t. Twelve month-ends (t-11 to t) are needed for all six cohorts. Do not forward-fill missing prices across months. Break ties in formation return by ticker name so results are deterministic. When fewer than six cohorts are valid, divide by the number of valid cohorts; with none, return all zeros. Guard against floating-point gross exposure slightly above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momentum-chan-1996 --match yes` (or `--match no --note "..."`)
