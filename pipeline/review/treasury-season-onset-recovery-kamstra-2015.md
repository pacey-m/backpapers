# Treasury Seasonal Cycle: Long in Autumn, Short in Spring (Onset/Recovery) (`treasury-season-onset-recovery-kamstra-2015`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Seasonal Variation in Treasury Returns (Mark J. Kamstra, Lisa A. Kramer, Maurice David Levi, 2015). https://doi.org/10.1561/104.00000021
- Found by: openalex (`doi:10.1561/104.00000021`); text used: open-access PDF (https://utoronto.scholaris.ca/bitstreams/10674acc-c628-4083-9d5e-b7a4b35a065f/download), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper documents a Treasury return seasonality (high in autumn, low in spring) that can be traded as a calendar rule on Treasury futures or ETFs with daily prices. The paper does not give a trading rule itself, so the long/flat/short rule below is our own construction from its monthly pattern.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports mean monthly excess returns by month but no strategy Sharpe ratio.

## Notes from extraction to coding
On the last session of each month, look at the calendar month that starts next (the month after the decision date) and set the weights from the table. Use the same weights for all three futures (total weight divided by 3). If a future has no data, skip the decision. Do not use any price signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review treasury-season-onset-recovery-kamstra-2015 --match yes` (or `--match no --note "..."`)
