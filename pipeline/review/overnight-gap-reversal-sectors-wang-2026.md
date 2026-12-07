# Intraday Reversal of Large Overnight Gaps (Sector ETF Proxy) (`overnight-gap-reversal-sectors-wang-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Signals Are Cheap, Trading Is Not: Why Vibe Trading Is Harder Than Vibe Coding (Haochuan Wang, 2026). https://doi.org/10.2139/ssrn.7734982
- Found by: ssrn (`doi:10.2139/ssrn.7734982`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper is mostly about trading costs, but it illustrates them with a concrete tradable signal: the same-day reversal of large overnight moves in US stocks. This can be approximated with the intraday engine. The index universe is daily-only and a hand-picked stock list would add survivorship bias, so the test uses sector ETFs as a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the overnight return from the previous session's last regular-hours close, not from the adjusted daily close, so that both prices are on the same basis. Skip trading until 60 prior relative-gap observations exist. If an ETF's standard deviation is zero or missing, give it weight 0. On early-close days, close-1 still refers to one minute before that day's close. The 09:31 decision should use only the first bar's open (and may use bars up to 09:31); do not use any later data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review overnight-gap-reversal-sectors-wang-2026 --match yes` (or `--match no --note "..."`)
