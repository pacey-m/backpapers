# Indonesia Thursday-Long, Friday-Short Weekday Spread (`thu-long-fri-short-eido-rita-2018`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Bad Friday, Monday Effect and Political Issue: Application of ARCH-GARCH Model to Analyze Seasonal Pattern of Stock Return (Maria Rio Rita, Sugeng Wahyudi, Harjum Muharam, 2018). https://doi.org/10.14419/ijet.v7i3.30.18152
- Found by: openalex (`doi:10.14419/ijet.v7i3.30.18152`); text used: open-access PDF (https://www.sciencepubco.com/index.php/ijet/article/download/18152/8154), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's testable finding is a day-of-week pattern (Thursday strongest, Friday weakest) in Indonesian large caps, which can be traded with the Indonesia ETF EIDO and daily closes. The GARCH and volume/frequency parts need data we lack and are not tradable signals.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekday of decision date: Tuesday -> +1, Wednesday -> -1, others 0. This accounts for the one-session execution lag. EIDO has traded since 2010.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review thu-long-fri-short-eido-rita-2018 --match yes` (or `--match no --note "..."`)
