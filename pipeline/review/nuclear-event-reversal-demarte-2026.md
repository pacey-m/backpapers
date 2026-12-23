# Nuclear Equities Reversal after Large Announcement-Type Moves (`nuclear-event-reversal-demarte-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Reversal after Commercial Agreements: Evidence from Nuclear Equities (Francesco De Marte, 2026). https://doi.org/10.2139/ssrn.7812020
- Found by: ssrn (`doi:10.2139/ssrn.7812020`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The announcement dataset (SEC filings) is not available, but the core idea, partial 10-session reversal of large event-day moves in nuclear stocks, can be proxied by fading large idiosyncratic one-day moves in nuclear-sector stocks against a sector ETF, using daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track entry date per position; exit when 10 sessions have elapsed since entry. Event detection uses data through the decision date; the engine fills at the next close. Need at least 61 sessions of history for sigma. Skip stocks with NaN. Recompute the URA hedge weight each day from the open stock weights. If a stock has no data on a day, ignore it.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review nuclear-event-reversal-demarte-2026 --match yes` (or `--match no --note "..."`)
