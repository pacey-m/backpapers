# Tuesday Effect in Emerging-Market Equities (`tuesday-effect-em-etf-hussain-2011`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Day of the Week Effect and Stock Returns: (Evidence from Karachi Stock Exchange-Pakistan) (Faryad Hussain, Muhammad Jahangir Ali, Kashif Hamid, Rana Shahid, Imdad Akash, Majid Imdad Khan, 2011). https://econpapers.repec.org/RePEc:fej:articl:v:3a:y:2011:i:3:p:25-31
- Found by: openalex (`title:day of the week effect and stock returns evidence from karachi stock exchange pakistan`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a simple weekday rule (Tuesday returns are significantly positive on the KSE-100). It can be tested on an emerging-market ETF proxy with daily closes, because Pakistani stocks and the index are not available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight decided at date t is executed at the close of t+1 and earns the return from t+1 to t+2. Position wanted: long EEM from Monday close to Tuesday close. So the target is +1 on the decision day that is the session before Monday (the last session of the prior week). It is 0 on all other decision days, including Monday. A simple implementation: on each decision date d, look up the next session n. If n is a Monday (or the first session of the week) and the session after n is a Tuesday, return 1.0. Otherwise return 0. Use the calendar from the price index.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tuesday-effect-em-etf-hussain-2011 --match yes` (or `--match no --note "..."`)
