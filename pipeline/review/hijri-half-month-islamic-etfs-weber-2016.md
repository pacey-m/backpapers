# Hijri Waxing-Half-Month Effect on Islamic-Country ETFs (`hijri-half-month-islamic-etfs-weber-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: More on Calendar Effects on Islamic Stock Markets (Christoph S. Weber, Philipp Nickol, 2016). https://doi.org/10.1515/rmeef-2015-0039
- Found by: openalex (`doi:10.1515/rmeef-2015-0039`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper (abstract only) studies calendar effects, including the Hijri calendar, on Islamic stock markets. This can be tested with a tabular Hijri calendar and US-listed Islamic-country ETFs, but the abstract gives no rule, so the specification is our own assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the Kuwaiti tabular algorithm from the Gregorian date, with the Julian day number of the date and the 30-year leap cycle, to get the Hijri day of month. Only the day of month is needed. The decision on a session sets the target weights, which execute at the next close per the engine, so no extra lag handling is needed. KSA data starts in 2015, so the full backtest is available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hijri-half-month-islamic-etfs-weber-2016 --match yes` (or `--match no --note "..."`)
