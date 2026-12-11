# Long-Memory Crash-Risk De-Risking of SPY (`long-memory-crash-cut-bhatti-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: Long Memory and Crash Risk (Angad singh Bhatti, 2026). https://doi.org/10.2139/ssrn.7742959
- Found by: ssrn (`doi:10.2139/ssrn.7742959`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The core signal, long memory in intraday S&P 500 prices measured during price stress, can be approximated with a Hurst-type estimator on SPY intraday bars, and the paper uses it to cut risk exposure. Only the abstract is available and the author's own estimator is not described, so every detail below is our assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the per-session H values from 5-minute bars: each H_d uses only returns inside sessions d-9..d, with no overnight returns. On the decision day, the bars available up to 15:55 are fine for H_d. Cache the H series if the engine allows it; otherwise recompute it from the history window, which needs about 262 sessions of 5-minute data. Skip sessions with fewer than 60 bars (half days) when forming the H history, but still count them as sessions for the 15-session hold. If var1 is 0 or VR <= 0, set H_d to NaN and treat the day as not high memory. For the stress test, use the max of the daily closes of the 63 previous sessions (excluding today) and compare it with the latest 5-minute close. Track the date of the last trigger in the strategy state, or infer it from the position's entry date. The first decision holds SPY at weight 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review long-memory-crash-cut-bhatti-2026 --match yes` (or `--match no --note "..."`)
