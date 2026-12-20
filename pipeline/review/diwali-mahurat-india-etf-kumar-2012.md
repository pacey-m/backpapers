# Post-Diwali (Mahurat) Window in Indian Equities (`diwali-mahurat-india-etf-kumar-2012`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Is There any Diwali Effect? (Umesh Kumar, 2012). https://www.indianjournaloffinance.co.in/index.php/IJF/article/view/72431
- Found by: openalex (`title:is there any diwali effect`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a calendar effect: excess returns in the 7 days after Diwali Mahurat trading on the Nifty. It can be tested with a US-listed India ETF and hard-coded Diwali dates.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Sessions are counted on the NYSE calendar. For each Mahurat date, find the last session <= date as day 0 and hold target 1.0 for days 0..6, and 0 elsewhere. Dates after the available data end are ignored. Use the decision-day index within the supplied price history to count sessions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review diwali-mahurat-india-etf-kumar-2012 --match yes` (or `--match no --note "..."`)
