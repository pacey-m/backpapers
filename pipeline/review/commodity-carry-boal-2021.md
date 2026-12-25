# Commodity Futures Curve Carry (Long-Short) (`commodity-carry-boal-2021`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Rethinking Commodities (Fiona Boal, Jim Wiederhold, 2021). https://doi.org/10.3905/jai.2021.1.132
- Found by: openalex (`doi:10.3905/jai.2021.1.132`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract says commodity futures curves create persistent, harvestable risk premia, which can be tested as a long-short term-structure carry strategy on the available commodity futures. The exact rule is not in the abstract, so it is filled with the standard choice from the literature.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's annualised roll yield for each market on the decision date. Skip markets with NaN or missing values. Break ties in roll yield by ticker in alphabetical order so the result is deterministic. No lookback warm-up is needed, so the first decision is the first month-end in the backtest.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-carry-boal-2021 --match yes` (or `--match no --note "..."`)
