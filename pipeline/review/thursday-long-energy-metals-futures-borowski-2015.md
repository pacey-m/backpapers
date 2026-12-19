# Thursday Long on Crude Oil and Copper Futures (`thursday-long-energy-metals-futures-borowski-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Analysis of Selected Seasonality Effects in Market of Rubber Future Contracts Quoted on Tokyo Commodity Exchange (Krzysztof Borowski, 2015). https://doi.org/10.5539/ijef.v7n9p15
- Found by: openalex (`doi:10.5539/ijef.v7n9p15#thursday-long-on-commodity-futures`); text used: open-access PDF (http://www.ccsenet.org/journal/index.php/ijef/article/download/52591/28113), read in memory
- One of several strategies in this paper: Thursday long on commodity futures: Daily rebalancing: hold +0.5 in each of CL=F and HG=F from Wednesday's close to Thursday's close, flat on other days, following the paper's significant positive Thursday effect in rubber.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's Thursday effect in rubber futures can be tested as a day-of-week rule on liquid CME futures (crude oil, copper) using daily settlement prices, since TOCOM rubber is not available. It is a calendar rule with a different signal and instruments than the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports average daily returns by weekday (Thursday 0.0861%, p=0.0252), but no Sharpe ratio.

## Notes from extraction to coding
Order timing: weights decided at the close of date t fill at the close of the next session. To hold from Wednesday close to Thursday close, on Tuesday's close (or the session before a Wednesday) return +0.5/+0.5, on Wednesday's close return no change, on Thursday's close return 0/0. Ignore rule 2's first sentence if it conflicts; use the Tuesday-decision version. Skip weeks with holidays on Wednesday or Thursday by staying flat. Weights never exceed 0.5 per instrument.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review thursday-long-energy-metals-futures-borowski-2015 --match yes` (or `--match no --note "..."`)
