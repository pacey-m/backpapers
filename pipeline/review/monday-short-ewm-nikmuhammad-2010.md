# Short the Monday Effect in Malaysian Equities (EWM) (`monday-short-ewm-nikmuhammad-2010`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Efficient Market Hypothesis and Market Anomaly: Evidence from Day-of-the Week Effect of Malaysian Exchange (Nik Maheran Nik Muhammad, Nik Muhammad Naziman Ab Rahman, 2010). https://doi.org/10.5539/ijef.v2n2p35
- Found by: openalex (`doi:10.5539/ijef.v2n2p35`); text used: open-access PDF (https://ccsenet.org/journal/index.php/ijef/article/download/5895/4676), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper documents a negative Monday return in Malaysian stocks. That can be traded as a short-Monday rule on the Malaysia country ETF (EWM) using daily closes.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekday logic must use the session calendar. Weights are applied with a one-session lag (fill at next close), so a weight of -1 set on Thursday earns the Friday-to-Monday return. Set weight to 0 on all other days. Handle holidays by using the last two sessions of the calendar week.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review monday-short-ewm-nikmuhammad-2010 --match yes` (or `--match no --note "..."`)
