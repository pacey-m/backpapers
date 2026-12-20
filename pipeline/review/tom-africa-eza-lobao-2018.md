# Turn-of-the-Month Effect in South African Equities (EZA) (`tom-africa-eza-lobao-2018`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Are African Stock Markets Inefficient? New Evidence on Seasonal Anomalies (Júlio Lob�ão, 2018). https://doi.org/10.2478/saeb-2018-0023
- Found by: openalex (`doi:10.2478/saeb-2018-0023`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract reports strong turn-of-the-month effects in most African markets. This can be tested with daily closes of the South Africa ETF EZA, with the rest of the paper's calendar effects left for later.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Determine month position from the dates in the price history. The 'last session of the month' is the last session whose month differs from the next session's month; on the live decision date, use the next NYSE session's date if known, otherwise the NYSE calendar. Weight is 1 on decision dates that are a month's last session or sessions 1-3 of a month; 0 otherwise. Return the weight dict on every date, with no 'no change' logic needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-africa-eza-lobao-2018 --match yes` (or `--match no --note "..."`)
