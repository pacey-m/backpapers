# Counter-Cyclical Equity Timing After Strong Multi-Year Returns (`natural-expectations-reversal-timing-fuster-2011`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Natural Expectations, Macroeconomic Dynamics, and Asset Pricing (Andreas Fuster, Benjamin M. Hebert, David Laibson, 2011). https://doi.org/10.1086/663989
- Found by: openalex (`doi:10.1086/663989`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w17301)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It predicts that equity excess returns are negatively predicted by lagged returns, so I implemented a price-only counter-cyclical timing rule on equity index futures, with every detail assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the return ES=F[t]/ES=F[t-504]-1 with the last available close on the month-end date. Weights are as stated. Return an empty or zero weight before 504 sessions of history exist.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review natural-expectations-reversal-timing-fuster-2011 --match yes` (or `--match no --note "..."`)
