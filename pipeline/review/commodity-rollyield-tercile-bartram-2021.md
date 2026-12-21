# Commodity Carry Terciles from Futures Roll Yield (`commodity-rollyield-tercile-bartram-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Navigating the Factor Zoo Around the World: An Institutional Investor Perspective (Söhnke M. Bartram, Harald Lohre, Peter F. Pope, Ananthalakshmi Ranganathan, 2021). https://doi.org/10.1007/s11573-021-01035-y
- Found by: openalex (`doi:10.1007/s11573-021-01035-y#commodity-carry-from-roll-yield`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s11573-021-01035-y.pdf), read in memory
- One of several strategies in this paper: Commodity carry from roll yield: Rank commodity futures on annualised roll yield (front vs next contract) and go long the top third and short the bottom third, rebalanced monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's commodity carry factor (long the top third and short the bottom third of commodities ranked by front-month time spread) can be built from the engine's CME futures roll yield. Only the paper's 10-day signal averaging and daily rebalancing are changed, to monthly rebalancing.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Read the roll yield from the engine's futures carry field on the decision date. Skip markets with NaN roll yield. Round k with Python round and enforce a minimum of 2. Weights must sum to about 0, with gross exactly 1.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review commodity-rollyield-tercile-bartram-2021 --match yes` (or `--match no --note "..."`)
