# Turn-of-the-Month Effect in Indian Equities (INDA) (`tom-india-etf-tadepalli-2021`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: An Enquiry into the Persistence of Turn-of-the-Month Effect on Stock Markets in India: Insights and Perspectives on a Seasonal Anomaly (Meher Shiva Tadepalli, Ravi Kumar Jain, and Bhimaraya A. Metri, 2021). https://doi.org/10.1177/2278533721994713
- Found by: openalex (`doi:10.1177/2278533721994713`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract documents a turn-of-the-month effect in Indian stock indices. The rule can be tested long-only with a liquid India ETF (INDA) on daily closes, using the standard turn-of-month window as the assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify the month-end session using the trading calendar of the price index (last session of each calendar month). Compute for each date its position from the month end (-2 = second-to-last session, -1 = last, 1,2,3 = first sessions of the next month). Weight is 1 for the decision dates at position -2, -1, 1 and 2 (the last of these exits at the next close, which is session 3), else 0. Check the lag against the engine's fill convention so that the held returns are the returns of sessions -1, 1, 2 and 3. Do not trade before INDA has enough history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-india-etf-tadepalli-2021 --match yes` (or `--match no --note "..."`)
