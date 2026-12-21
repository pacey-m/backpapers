# Monday-Only Long-Dollar G10 FX Basket (`monday-long-usd-g10-fx-latif-2012`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Market Efficiency, Market Anomalies, Causes, Evidences, and Some Behavioral Aspects of Market Anomalies (Madiha Latif, Shanza Arshad, Mariam Fatima, Samia Farooq, 2012). https://www.researchgate.net/profile/Madiha_Latif2/publication/261174543_Market_Efficiency_Market_Anomalies_Causes_Evidences_and_Some_Behavioral_Aspects_of_Market_Anomalies/links/00b495336ce78844f9000000.pdf?disableCoverPage=true
- Found by: openalex (`title:market efficiency market anomalies causes evidences and some behavioral aspects of market anomalies#monday-effect-fx`); text used: abstract only (no open full text)
- One of several strategies in this paper: Monday-effect FX: G10 currency pairs (e.g. EUR_USD, USD_JPY, AUD_USD): test a day-of-week effect by holding the pair long on one weekday and flat otherwise, trading daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract only names calendar anomalies such as the Monday effect, so I implemented a day-of-week FX rule on G10 pairs with every detail assumed. It trades currencies, so its returns should differ from the main equity entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are nonzero only on Thursday decision dates. They are zero on all other days, including Friday, which triggers the exit at Monday's close. If Friday or Monday is a missing session, use the weekday calendar: set the position when the next session is a Friday and flatten on the decision date that is a Friday. Expect rollover interest to accrue for three calendar days over the weekend.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review monday-long-usd-g10-fx-latif-2012 --match yes` (or `--match no --note "..."`)
