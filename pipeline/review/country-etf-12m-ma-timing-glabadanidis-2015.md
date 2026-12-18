# Country ETF 12-Month Moving Average Timing (`country-etf-12m-ma-timing-glabadanidis-2015`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Market Timing With Moving Averages (Paskalis Glabadanidis, 2015). https://doi.org/10.1111/irfi.12052
- Found by: openalex (`doi:10.1111/irfi.12052#country-etf-12-month-ma-timing`); text used: abstract only (no open full text)
- One of several strategies in this paper: Country ETF 12-month MA timing: Equal-slice 12-month MA rule on country ETFs (EWJ, EWG, EWU, EWC, EWA, EWQ, EWH), monthly, holding each only while above its MA, otherwise cash.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a moving-average timing rule that is also tested on seven international markets; it can be implemented with country ETFs and monthly closes. This entry is distinct from the main entry because it uses a different universe (country ETFs) and a 12-month window.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end close = last NYSE session of each calendar month. Need 12 month-end observations; hold cash until available. Trade at the next session's close per engine convention.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review country-etf-12m-ma-timing-glabadanidis-2015 --match yes` (or `--match no --note "..."`)
