# First Half-Hour Return Predicts Last Half-Hour Return (SPY) (`first-halfhour-lasthalfhour-spy-hossain-2021`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: THE IMPACT OF INTRADAY MOMENTUM ON STOCK RETURNS: EVIDENCE FROM S&P500 AND CSI300 (Saddam Hossain, Beáta Gavurová, Xianghui Yuan, Morshadul Hasan, Judit Oláh, 2021). https://doi.org/10.15240/tul/001/2021-4-008
- Found by: openalex (`doi:10.15240/tul/001/2021-4-008`); text used: open-access PDF (https://doi.org/10.15240/tul/001/2021-4-008), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's timing rule (go long or short the last half-hour of the day according to the sign of the first half-hour return, following Gao et al. 2018) can be traded with 1-minute SPY bars in the intraday engine.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
r1 uses the 10:00 decision-time close versus the prior session's 16:00 close (the first row of each day needs the previous day). Skip days with missing bars. Weight is 0 outside 15:30-16:00.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review first-halfhour-lasthalfhour-spy-hossain-2021 --match yes` (or `--match no --note "..."`)
