# January and April Seasonality in Currency Futures (`fx-jan-april-tse-2017`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Return seasonality in the foreign exchange market (Yiuman Tse, 2017). https://doi.org/10.1080/13504851.2017.1290766
- Found by: openalex (`doi:10.1080/13504851.2017.1290766`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The January and April seasonal pattern in G10 currency futures can be traded with the listed CME currency futures and the calendar alone. The abstract gives no portfolio details, so these are filled with standard choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The month about to begin is (decision date month % 12) + 1. Return explicit zero weights at month-ends other than December and March, not 'no change'. No price history or lookback is needed beyond checking that each future has a current price.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-jan-april-tse-2017 --match yes` (or `--match no --note "..."`)
