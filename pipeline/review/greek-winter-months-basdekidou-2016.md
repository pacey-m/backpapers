# Greek Equity Winter-Months Calendar Rule (`greek-winter-months-basdekidou-2016`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Personalized Temporal Trading Functionalities Engaged in Calendar Market Anomalies: Empirical Evidences from the 2007 and 2009 Financial Crises (Vasiliki Basdekidou, 2016). https://doi.org/10.4172/2167-0234.1000225
- Found by: openalex (`doi:10.4172/2167-0234.1000225`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It says Greek stocks show strong monthly calendar anomalies, so I implemented a simple fixed month-of-year rule on the Greek equity ETF (GREK), with every unstated detail filled in as an assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
At the last session of month m, look at month m+1 (use the decision date's month, so December maps to January). Weight is 1.0 if the next month is in {11,12,1,2,3,4}, otherwise 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review greek-winter-months-basdekidou-2016 --match yes` (or `--match no --note "..."`)
