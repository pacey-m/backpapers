# Turn-of-Year Emerging-Minus-Developed Equity Spread (`turn-of-year-em-minus-dm-nwachukwu-2015`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Testing the weak-form efficiency of stock markets: A comparative study of emerging and industrialised economies (Jacinta C. Nwachukwu, Omowunmi Shitta, 2015). https://doi.org/10.1108/ijoem-07-2013-0115
- Found by: openalex (`doi:10.1108/ijoem-07-2013-0115`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract documents a turn-of-the-calendar-year effect that is stronger in emerging than in developed markets. I implemented it as a seasonal spread between ETFs, with all details filled in by assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On each date compute whether it lies in the window: the date is the last session of December, or any session in January before the last session of January. Hold the target from that decision date. Return all-zero weights at the last January session and outside the window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review turn-of-year-em-minus-dm-nwachukwu-2015 --match yes` (or `--match no --note "..."`)
