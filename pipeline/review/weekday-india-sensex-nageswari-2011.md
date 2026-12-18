# Day-of-the-Week Effect in Indian Equities (Monday Exclusion) (`weekday-india-sensex-nageswari-2011`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: An Empirical Study on Seasonal Analysis in the Indian Stock Market (P. Nageswari, 2011). https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3681291
- Found by: openalex (`title:an empirical study on seasonal analysis in the indian stock market`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a day-of-the-week and month-of-the-year seasonality test on the BSE Sensex. It can be traded as a calendar rule on a liquid US-listed India ETF, with all unstated details filled in as assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Check the timing convention: the weight set on decision date t earns the return from t+1 close to t+2 close. Pick the weight on each date so that Monday-session returns are excluded. Concretely, weight 0 on the last session of a week (usually Friday) and 1.0 on every other session, including Monday; this leaves Tuesday to Friday held. If the engine instead applies the weight to the return ending at t+1, shift it accordingly. Trading happens every week, so costs matter.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekday-india-sensex-nageswari-2011 --match yes` (or `--match no --note "..."`)
