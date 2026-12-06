# January Effect in Indonesian Large Caps (Early-January Window) (`january-effect-indonesia-trisnawati-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: Unveiling the Persistence of January Effect: A Comparative Analysis of Abnormal Returns in the Capital Market (Novi Trisnawati, Satia Nur Maharani, Rizky Firmansyah, Sendi Nopita Sari, 2026). https://doi.org/10.5281/zenodo.24861600
- Found by: openalex (`doi:10.5281/zenodo.24861600`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper tests a calendar anomaly (the January effect) in Indonesian large-cap stocks, which can be expressed as a seasonal timing rule on an Indonesian equity ETF using daily closes. Only the abstract is available and the paper finds no significant effect, so the test is a loose, low-confidence proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify sessions from the price index dates. For the entry, the current date is the second-to-last December session when the next session is still in December and the session after it is in January. Because the function only sees history up to the current date, use the NYSE calendar if the engine provides it; otherwise use a deterministic check: the date is in December and there is exactly one weekday trading session left in December, excluding Dec 25 and weekends. For the exit, count the January sessions in the history index up to and including today, and exit when the count equals 6. If the first decision falls inside the window, do not enter mid-window. Return no change on all other days.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-effect-indonesia-trisnawati-2026 --match yes` (or `--match no --note "..."`)
