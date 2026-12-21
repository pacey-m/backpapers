# Lunar Waxing-Half Bitcoin Timing (`lunar-waxing-btc-lee-2014`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Do lunar phases affect US REIT returns? (M-T Lee, M-L Lee, B-H Chiu, C-L Lee, 2014). https://doi.org/10.1080/10293523.2014.11082570
- Found by: openalex (`doi:10.1080/10293523.2014.11082570#lunar-phase-on-bitcoin`); text used: abstract only (no open full text)
- One of several strategies in this paper: Lunar phase on Bitcoin: Long BTC-USD during the waxing half of the lunar cycle and flat otherwise, daily rebalancing on the 24/7 crypto calendar.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The lunar phase can be computed deterministically from the calendar, so the waxing-half rule can be tested on BTC-USD with daily data. The paper's REIT results are not available here (abstract only), so this is a distinct crypto application of the lunar effect.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the phase with pure datetime arithmetic (no external libraries). Reference new moon: 2000-01-06 18:14 UTC. Synodic month: 29.530588853 days. The weight for the decision on day t is determined by the age at 12:00 UTC of day t+2. Go flat (0) when the age is outside the waxing half. Only the weight changes at phase flips, so trades occur about every 14.8 days.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lunar-waxing-btc-lee-2014 --match yes` (or `--match no --note "..."`)
