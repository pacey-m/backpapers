# Turn-of-the-Month Effect in Treasury Futures (`tom-treasury-futures-latif-2012`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Market Efficiency, Market Anomalies, Causes, Evidences, and Some Behavioral Aspects of Market Anomalies (Madiha Latif, Shanza Arshad, Mariam Fatima, Samia Farooq, 2012). https://www.researchgate.net/profile/Madiha_Latif2/publication/261174543_Market_Efficiency_Market_Anomalies_Causes_Evidences_and_Some_Behavioral_Aspects_of_Market_Anomalies/links/00b495336ce78844f9000000.pdf?disableCoverPage=true
- Found by: openalex (`title:market efficiency market anomalies causes evidences and some behavioral aspects of market anomalies`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a survey of calendar anomalies with no single specified rule, so I implemented the turn-of-month effect from its calendar-anomaly discussion. I applied it to Treasury futures, a market that is not heavily covered elsewhere in the library, and filled all unstated details with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify the last session of each month from the NYSE calendar in the history provided. If the first or second session of a month is not in the history, stay flat. Weights are 0.5/0.5 inside the window and 0 outside. The window is on for the last session of the month and the 1st session of the next month; the 2nd session sets weights to 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-treasury-futures-latif-2012 --match yes` (or `--match no --note "..."`)
