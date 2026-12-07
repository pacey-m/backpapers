# Singapore Turn-of-the-Month Window (EWS) (`tom-singapore-roup-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: The Turn of the Month Is at the End of the Month in Jakarta: Calendar Premia in Southeast Asian Equity Markets, Their Anatomy and Decay, 2000–2026 (Abdul Roup, 2026). https://doi.org/10.5281/zenodo.24680410
- Found by: openalex (`doi:10.5281/zenodo.24680410#singapore-standard-turn-of-month-window`); text used: abstract only (no open full text)
- One of several strategies in this paper: Singapore standard turn-of-month window: Hold the iShares MSCI Singapore ETF (EWS) from the last trading day of the month through the third trading day of the next month, cash otherwise. The paper found its strongest full-sample index-level TOM premium in Singapore. Uses daily rebalancing with a calendar-based entry and exit.
- Model: claude-opus-5-5
- Decision: replicate. The standard turn-of-month window (last trading day plus the first three trading days of the next month) is a calendar rule that needs only daily closes, and EWS is a liquid, long-listed proxy for the Singapore index. It uses a different market (Singapore via EWS) and a different window from the main Indonesian end-of-month entry, so it is a separate test.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Abstract only: the full-sample Singapore TOM premium is +0.078% per day over non-window days (month-aggregated t = 2.26). No Sharpe ratio is given.

## Notes from extraction to coding
Projecting two sessions ahead needs future NYSE trading days, which the price history cannot supply.

1. Build the NYSE holiday set with pandas and math only:
   - New Year's Day, observed: Saturday holidays move to Friday except New Year's Day; Sunday holidays move to Monday.
   - MLK Day: 3rd Monday of January.
   - Presidents' Day: 3rd Monday of February.
   - Good Friday: Easter Sunday minus 2 days, with Easter from the anonymous Gregorian algorithm.
   - Memorial Day: last Monday of May.
   - Juneteenth: from 2022, observed.
   - Independence Day: observed.
   - Labor Day: 1st Monday of September.
   - Thanksgiving: 4th Thursday of November.
   - Christmas: observed.
   - Optionally the special closures in 2018-12-05 and 2025-01-09.

2. Generate weekdays minus holidays from the decision date forward, and take sessions t+1 and t+2.

3. Session t+2 is in the window if either:
   - it is the last session of its month, i.e. the session after it falls in a different month; or
   - its rank within its month (1-based) is at most 3.

Return weight 1.0 or 0.0 every day. Returning 'no change' when the target equals the current weight is equivalent.

At the first decision, apply the same rule with no special case.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-singapore-roup-2026 --match yes` (or `--match no --note "..."`)
