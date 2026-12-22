# Friday Effect on an Africa ETF (Nigerian day-of-week proxy) (`friday-long-africa-etf-onoh-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Day of the Week Effect: Evidence from the Nigerian Stock Exchange (John Okey Onoh, Obianuju Edith Ndu-Okereke, 2016). https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID2865131_code1215839.pdf?abstractid=2865131&mirid=1
- Found by: openalex (`title:day of the week effect evidence from the nigerian stock exchange`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The Friday-return effect can be tested with a daily calendar rule. The Nigerian exchange is not tradable here, so the test uses a US-listed Africa ETF (AFK) as a proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the session calendar weekday of each date. On a Wednesday decision date, return {AFK: 1.0}. On a Thursday decision date, return {AFK: 0.0}. Otherwise return no change or 0. Handle holidays simply: if the Friday is missing, exit on the last session of the week by setting 0 on the decision date before it.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review friday-long-africa-etf-onoh-2016 --match yes` (or `--match no --note "..."`)
