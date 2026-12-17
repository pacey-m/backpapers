# Trend-Gated Volatility-Targeted Nasdaq-100 with AIMD Throttle (`aimd-trend-voltarget-qqq-chadeffaud-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Passing a Two-Phase Capital Evaluation as a First-Passage Problem: Sizing-Invariant Ceilings, a Path-Exact Judge, and Machine Learning as a Hypothesis Generator (Mahé Chadeffaud, 2026). https://doi.org/10.5281/zenodo.25088621
- Found by: openalex (`doi:10.5281/zenodo.25088621`); text used: open-access PDF (https://zenodo.org/records/25088622/files/paper-MaheChadeffaud.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's final policy is a daily-price rule on the Nasdaq-100: long above the 200-day average, volatility-targeted, with an AIMD size throttle. A simplified version can be tested on QQQ closes. The prop-firm barriers, hourly bars, CFD financing and HMM/jump-model gates cannot be reproduced and are listed as deviations.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Replay the strategy's own daily returns from the start of the history window (about 700 sessions) to maintain m, k and equity. Use the weight decided the previous day as the weight held during day t, with the engine's one-day execution lag. Until 200 closes and 60 returns exist, stay flat. Skip the volatility gate until 120 volatility observations exist. Use simple QQQ returns for the strategy return and log returns for the volatility.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review aimd-trend-voltarget-qqq-chadeffaud-2026 --match yes` (or `--match no --note "..."`)
