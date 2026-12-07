# Short-Hold Weekly Moving-Average Breakouts in 3X Leveraged ETFs (`weekly-ma-breakout-3x-etf-han-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: FHAT Technical Note 066: Impulse Duration and Post-Peak Drawdowns After Weekly Moving-Average Breakouts in 3X ETFs (韩英善, 2026). https://doi.org/10.5281/zenodo.24036762
- Found by: openalex (`doi:10.5281/zenodo.24036762`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes an event study of short momentum bursts after weekly moving-average breakouts in 3X leveraged ETFs. That suggests a tradable rule: buy each ETF when its weekly close breaks above a weekly moving average and hold for the median impulse length of 3-4 trading days. It needs only daily closes of ETFs listed since 2010. Only the abstract is available, so all parameters are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Detect the last session of the week by checking whether the next NYSE session falls in a different ISO week. With only history available, treat a session as week-end if its weekday is Friday, or if the next weekday is a known holiday; a simpler robust choice is to evaluate the signal on each session whose date's ISO week differs from the next business day's ISO week, using pandas BDay with an NYSE holiday caveat. Build the weekly series by resampling closes to calendar weeks and taking the last available close. Exclude the current partial week unless today is the week's last session. At least 21 completed weeks are needed before the first signal. Track the entry date as the fill date the engine reports. Count 'sessions since entry' using the price index. Stop check: the highest close is taken over sessions from the entry date to today inclusive. If SOXS and SOXL are both triggered in the same week (rare), hold both.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekly-ma-breakout-3x-etf-han-2026 --match yes` (or `--match no --note "..."`)
