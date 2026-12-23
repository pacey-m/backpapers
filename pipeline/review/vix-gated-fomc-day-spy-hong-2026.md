# VIX-Gated Long SPY on FOMC Announcement Days (`vix-gated-fomc-day-spy-hong-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Testing for Predictability in Functional Responses: An Application to the Pre-FOMC Drift (Seok Young Hong, Won‐Ki Seo, Dakyung Seong, 2026). https://arxiv.org/abs/2612.31923
- Found by: openalex (`arxiv:2612.31923`); text used: arXiv HTML (https://arxiv.org/html/2612.31923), cut to the first 200,000 of 242,530 characters
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mainly an econometric test, but its finding that higher VIX predicts a larger pre-FOMC return path gives a tradable rule: hold SPY into scheduled FOMC announcement days when the VIX is elevated. This can be tested with daily closes and a hard-coded FOMC calendar. The intraday curve itself cannot be traded with the engine.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hard-code the scheduled FOMC announcement dates (second day of each meeting). 2018: 01-31, 03-21, 05-02, 06-13, 08-01, 09-26, 11-08, 12-19. 2019: 01-30, 03-20, 05-01, 06-19, 07-31, 09-18, 10-30, 12-11. 2020: 01-29, 03-18, 04-29, 06-10, 07-29, 09-16, 11-05, 12-16. 2021: 01-27, 03-17, 04-28, 06-16, 07-28, 09-22, 11-03, 12-15. 2022: 01-26, 03-16, 05-04, 06-15, 07-27, 09-21, 11-02, 12-14. 2023: 02-01, 03-22, 05-03, 06-14, 07-26, 09-20, 11-01, 12-13. 2024: 01-31, 03-20, 05-01, 06-12, 07-31, 09-18, 11-07, 12-18. 2025: 01-29, 03-19, 05-07, 06-18, 07-30, 09-17, 10-29, 12-10. 2026: 01-28, 03-18, 04-29, 06-17, 07-29, 09-16, 10-28, 12-09. Orders fill at the next session's close: a +1 decision at the t-2 close earns the t-1 to t return only partly. Check the timing so the position is held over the announcement-day return, meaning it is entered at the t-1 close and exited at the t close. The ^VIX weight must always be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vix-gated-fomc-day-spy-hong-2026 --match yes` (or `--match no --note "..."`)
