# Turn-of-Month Effect in Cyclical Sector ETFs (PSX-inspired) (`tom-cyclical-sector-etfs-rehman-2025`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Decoding temporal anomalies in interday stock returns: calendar and seasonal patterns in the Pakistan Stock Exchange (Muhammad Saffi ur Rehman, Faid Gul, 2025). https://doi.org/10.1108/jiabr-02-2025-0108
- Found by: openalex (`doi:10.1108/jiabr-02-2025-0108`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's strongest finding, the turn-of-month effect in cyclical sectors (cement, banks, energy), can be tested with a calendar rule. Pakistani stocks are not available, so US cyclical Select Sector ETFs serve as the proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Derive month-start and month-end session counts from the dates in the available history, using NYSE sessions only. Return 'no change' on days without a signal. On the first call, hold cash unless the date falls inside an open window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-cyclical-sector-etfs-rehman-2025 --match yes` (or `--match no --note "..."`)
