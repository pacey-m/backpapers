# Gold Friday Weekday Effect (`friday-gold-weekday-hilmola-2026`)

- Outcome: **published** on 2026-12-15 (AI-generated, unverified)
- Paper: Do weekdays still affect daily gold prices? (Olli‐Pekka Hilmola, 2026). https://doi.org/10.1080/23322039.2026.2775148
- Found by: openalex (`doi:10.1080/23322039.2026.2775148`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/23322039.2026.2775148?needAccess=true)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract reports that gold futures rose slightly on Fridays and that Monday is no longer a day to avoid. This gives a testable weekday rule on gold futures (GC=F), which the engine supports. It is implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Target weight is 1.0 when the decision date is a Wednesday or Thursday, else 0, so the position is held from the Thursday close to the Friday close, given next-close execution. Treat the rules list's first three bullets as exploratory and use the 'Simplified implementation' bullet. Handle holidays by looking at whether the next session is a Friday: hold from the close before it through the Friday close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review friday-gold-weekday-hilmola-2026 --match yes` (or `--match no --note "..."`)
