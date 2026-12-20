# Day-of-Week Effect: Long Friday, Short Monday in Developed-Market ETFs (`dow-friday-monday-developed-etfs-cinko-2015`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Analyzing the Existence of the Day of the Week Effect in Selected Developed Country Stock Exchanges (Murat Çinko, Emin Avcı, Aslı Aybars, Mehtap Öner, 2015). https://doi.org/10.5539/ijef.v7n5p96
- Found by: openalex (`doi:10.5539/ijef.v7n5p96`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a day-of-week effect (weak Monday, strong Friday) in developed-market indices. It can be tested with daily closes of developed-country ETFs, so I implemented a Friday-long / Monday-short rule from the abstract alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The decision date's weekday determines the target weights: Wed -> +0.1 each, Thu -> -0.1 each, Fri/Mon/Tue -> 0. This relies on next-close execution, so the long is held over Friday's return and the short over Monday's return. Handle holiday weeks by using the actual weekday of the decision date. Drop any ETF with missing prices in the window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dow-friday-monday-developed-etfs-cinko-2015 --match yes` (or `--match no --note "..."`)
