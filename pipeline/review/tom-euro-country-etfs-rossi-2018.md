# Turn-of-the-Month Effect in Four Eurozone Country ETFs (`tom-euro-country-etfs-rossi-2018`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Efficient Market Hypothesis And Stock Market Anomalies: Empirical Evidence In Four European Countries (Matteo Rossi, Ardi Gunardi, 2018). https://doi.org/10.19030/jabr.v34i1.10111
- Found by: openalex (`doi:10.19030/jabr.v34i1.10111`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It studies calendar anomalies in French, German, Italian and Spanish stock indices, which can be tested with country ETFs and daily closes. I implemented the turn-of-month effect, the most standard calendar rule, with all details assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify month boundaries from the sessions in the price index. Compute n_from_end by counting the sessions remaining in the same calendar month after the decision date. This is known from the calendar, not from future prices; if the future session list is unavailable, use a business-day calendar for the NYSE. Return all-zero weights outside the window. Because the window is entered and exited each month, the strategy trades about twice a month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-euro-country-etfs-rossi-2018 --match yes` (or `--match no --note "..."`)
