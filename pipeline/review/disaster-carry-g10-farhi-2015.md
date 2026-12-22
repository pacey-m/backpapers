# G10 Carry Trade as Disaster-Risk Premium (`disaster-carry-g10-farhi-2015`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Rare Disasters and Exchange Rates * (Emmanuel Farhi, Xavier Gabaix, 2015). https://doi.org/10.1093/qje/qjv040
- Found by: openalex (`doi:10.1093/qje/qjv040`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its main tradable implication is that the carry trade earns a disaster-risk premium, so I test a G10 carry portfolio. The option-based predictions need data we don't have.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hold the previous positions if interest-rate data is missing on a date. Break rate ties by the order of the instruments list.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review disaster-carry-g10-farhi-2015 --match yes` (or `--match no --note "..."`)
